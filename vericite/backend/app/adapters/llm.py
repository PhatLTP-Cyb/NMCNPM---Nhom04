"""LLM chỉ BÓC TÁCH trích dẫn, không bao giờ phán đoán đúng/sai."""
import json
import os
import re
import time
from dataclasses import dataclass
from typing import Callable

import httpx
from pydantic import BaseModel, Field, ValidationError

from app.core.config import settings

PROMPT_VERSION = "extract-v1"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

_DOI_RE = re.compile(r"10\.\d{4,9}/[^\s,;\"')\]>]+", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)")
_MSSV_LABEL_RE = re.compile(
    r"(?i)(\b(?:mssv|mã\s*số\s*sinh\s*viên|mã\s*sv|student\s*id)\b\s*[:\-–]?\s*)([A-Za-z0-9]{6,12})"
)
_NAME_LINE_RE = re.compile(
    r"(?im)^(\s*(?:họ\s*và\s*tên|họ\s*tên|sinh\s*viên\s*thực\s*hiện|sinh\s*viên|người\s*thực\s*hiện|student\s*name)\s*[:\-–]\s*)(.+)$"
)


def strip_pii(text: str) -> str:
    """Loại bỏ họ tên người nộp, email, MSSV và SĐT trước khi gửi văn bản sang LLM (NFR-05)."""
    cleaned = _NAME_LINE_RE.sub(r"\1[HO_TEN]", text)
    cleaned = _MSSV_LABEL_RE.sub(r"\1[MSSV]", cleaned)
    cleaned = _EMAIL_RE.sub("[EMAIL]", cleaned)
    cleaned = _PHONE_RE.sub("[SDT]", cleaned)
    return cleaned


def _extract_doi(text: str | None) -> str | None:
    if not text:
        return None
    m = _DOI_RE.search(text)
    return m.group(0).rstrip(".,;)") if m else None


@dataclass
class Citation:
    raw_text: str
    authors: str
    year: int | None
    title: str
    venue: str | None
    doi: str | None


class LLMError(Exception):
    """Lỗi khi gọi hoặc giải mã kết quả từ dịch vụ LLM."""


class _ExtractedCitationSchema(BaseModel):
    raw_text: str = Field(min_length=1)
    authors: str = ""
    year: int | None = None
    title: str = Field(min_length=1)
    venue: str | None = None
    doi: str | None = None


class _ExtractedResponseSchema(BaseModel):
    citations: list[_ExtractedCitationSchema]


_GEMINI_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "citations": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "raw_text": {"type": "STRING"},
                    "authors": {"type": "STRING"},
                    "year": {"type": "INTEGER", "nullable": True},
                    "title": {"type": "STRING"},
                    "venue": {"type": "STRING", "nullable": True},
                    "doi": {"type": "STRING", "nullable": True},
                },
                "required": ["raw_text", "authors", "title"],
            },
        }
    },
    "required": ["citations"],
}

_SYSTEM_PROMPT = (
    "Bạn là công cụ bóc tách danh mục tài liệu tham khảo học thuật. "
    "Hãy tìm tất cả các trích dẫn (hỗ trợ APA, IEEE, Harvard, Vancouver...) trong văn bản đầu vào "
    "và trả về JSON đúng theo schema.\n"
    "QUY TẮC BẮT BUỘC:\n"
    "1. CHỈ bóc tách thông tin, TUYỆT ĐỐI KHÔNG phán đoán trích dẫn đúng hay sai, không sửa lỗi năm/tác giả.\n"
    "2. Trường raw_text phải sao chép NGUYÊN VĂN từng ký tự từ văn bản đầu vào để hệ thống đối chiếu vị trí.\n"
    "3. Không bịa thêm trích dẫn không có trong văn bản. Nếu không có trích dẫn nào, trả về danh sách rỗng."
)


class FakeLLM:
    """Bản giả cho môi trường không có GEMINI_API_KEY và unit test: hỗ trợ APA và IEEE."""

    model_version = "fake-llm"
    _apa = re.compile(r"^(?P<authors>.+?)\s*\((?P<year>\d{4})\)\.\s*(?P<title>[^.]+)\.\s*(?P<venue>[^.,]+)?")
    _ieee = re.compile(
        r"^(?:\[\d+\]\s*)?(?P<authors>.+?),\s*[\"\u201c](?P<title>[^\"\u201d]+?)[\.,]?[\"\u201d]\s*,?\s*(?P<rest>.*)$"
    )
    _year = re.compile(r"\b(1[89]\d{2}|20\d{2}|2100)\b")
    # Tác giả IEEE viết tắt tên ("A. Vaswani"): thiếu chữ viết tắt thì là câu văn có ngoặc kép, không phải trích dẫn
    _initial = re.compile(r"\b[A-Z]\.")

    def extract(self, text: str) -> list[Citation]:
        found: list[Citation] = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            apa = self._apa.match(line)
            if apa:
                found.append(Citation(
                    raw_text=line,
                    authors=apa["authors"].strip(),
                    year=int(apa["year"]),
                    title=apa["title"].strip(),
                    venue=(apa["venue"] or "").strip() or None,
                    doi=_extract_doi(line),
                ))
                continue
            ieee = self._ieee.match(line)
            if ieee and self._initial.search(ieee["authors"]) and self._year.search(ieee["rest"]):
                rest = ieee["rest"].strip()
                year_m = self._year.search(rest)
                year = int(year_m.group(1)) if year_m else None
                # Lấy tên nơi đăng đứng trước vol./pp./năm/doi
                venue_part = re.split(r",\s*(?:vol\.|no\.|pp?\.|doi:|https?://|\d{4}\b)", rest, maxsplit=1, flags=re.IGNORECASE)[0]
                venue = venue_part.strip(" ,.") or None
                if venue and venue.isdigit():
                    venue = None
                found.append(Citation(
                    raw_text=line,
                    authors=ieee["authors"].strip(),
                    year=year,
                    title=ieee["title"].strip().rstrip(".,"),
                    venue=venue,
                    doi=_extract_doi(line),
                ))
        return found


class GeminiLLM:
    """Adapter gọi Gemini REST API (mặc định gemini-3.5-flash-lite) trả JSON theo schema."""

    _BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        timeout: float = 30.0,
        max_retries: int = 2,
        base_delay: float = 0.5,
        client: httpx.Client | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ):
        self._api_key = api_key
        self.model_version = model
        self._timeout = timeout
        self._max_retries = max_retries
        self._base_delay = base_delay
        self._client = client
        self._sleep = sleep_fn

    def _build_payload(self, sanitized_text: str) -> dict:
        return {
            "systemInstruction": {"parts": [{"text": _SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": sanitized_text}]}],
            "generationConfig": {
                "temperature": 0,
                "responseMimeType": "application/json",
                "responseSchema": _GEMINI_RESPONSE_SCHEMA,
            },
        }

    def _parse_response(self, body: dict) -> list[Citation]:
        try:
            parts = body["candidates"][0]["content"]["parts"]
            raw_json = "".join(p.get("text", "") for p in parts).strip()
            parsed = _ExtractedResponseSchema.model_validate(json.loads(raw_json))
        except (KeyError, IndexError, TypeError, json.JSONDecodeError, ValidationError) as exc:
            raise LLMError(f"Phản hồi Gemini không hợp lệ theo JSON schema: {exc}") from exc

        results: list[Citation] = []
        for item in parsed.citations:
            doi = _extract_doi(item.doi) or _extract_doi(item.raw_text)
            venue = item.venue.strip() if item.venue and item.venue.strip() else None
            results.append(Citation(
                raw_text=item.raw_text,
                authors=item.authors.strip(),
                year=item.year,
                title=item.title.strip(),
                venue=venue,
                doi=doi,
            ))
        return results

    def extract(self, text: str) -> list[Citation]:
        sanitized = strip_pii(text)
        url = f"{self._BASE_URL}/{self.model_version}:generateContent"
        headers = {"x-goog-api-key": self._api_key, "Content-Type": "application/json"}
        payload = self._build_payload(sanitized)

        client = self._client or httpx.Client(timeout=self._timeout)
        close_after = self._client is None
        try:
            last_exc: Exception | None = None
            for attempt in range(self._max_retries + 1):
                try:
                    resp = client.post(url, headers=headers, json=payload)
                    if resp.status_code in RETRYABLE_STATUS_CODES:
                        last_exc = LLMError(f"Gemini trả mã tạm thời HTTP {resp.status_code}")
                        if attempt < self._max_retries:
                            self._sleep(self._base_delay * (2 ** attempt))
                            continue
                        raise last_exc
                    if resp.status_code >= 400:
                        raise LLMError(f"Gemini trả lỗi HTTP {resp.status_code}")
                    return self._parse_response(resp.json())
                except (httpx.TimeoutException, httpx.RequestError) as exc:
                    last_exc = exc
                    if attempt < self._max_retries:
                        self._sleep(self._base_delay * (2 ** attempt))
                        continue
                    raise LLMError(f"Lỗi kết nối tới Gemini: {exc}") from exc
            raise LLMError(str(last_exc or "Không thể gọi Gemini"))
        finally:
            if close_after:
                client.close()


def get_llm():
    api_key = (settings.gemini_api_key or os.environ.get("GEMINI_API_KEY") or "").strip()
    if api_key:
        return GeminiLLM(
            api_key=api_key,
            model=settings.gemini_model,
            timeout=settings.external_timeout_seconds,
        )
    return FakeLLM()
