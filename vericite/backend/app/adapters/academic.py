"""CSDL học thuật. Bản giả giữ vài bản ghi cố định; bản thật gọi CrossRef API có thử lại khi lỗi mạng."""
import os
import re
import time
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Callable
from urllib.parse import quote

import httpx

from app.adapters.llm import Citation
from app.core.config import settings
from app.pipeline.fingerprint import normalize

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _first_surname(authors: str | None) -> str:
    """Họ tác giả đầu, chuẩn hóa: 'Walters, W. H., & ...' -> 'walters'; 'W. H. Walters and ...' -> 'walters'."""
    if not authors or not authors.strip():
        return ""
    first = re.split(r"\s+(?:and|&)\s+|;", authors.strip(), maxsplit=1, flags=re.IGNORECASE)[0].strip()
    part = first.split(",")[0] if "," in first else first
    tokens = [t for t in normalize(part).split() if len(t) > 1]
    if not tokens:
        return ""
    return tokens[0] if "," in first else tokens[-1]


class AcademicLookupError(Exception):
    """Lỗi mạng, quá thời gian chờ hoặc mã 429/5xx sau khi đã thử lại."""


@dataclass
class Record:
    authors: str
    year: int | None
    title: str
    venue: str
    url: str
    doi: str | None = None
    matched_by: str = "title"  # "doi" hoặc "title"


def clean_doi(doi: str | None) -> str | None:
    if not doi:
        return None
    cleaned = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"^doi:\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip().rstrip(".,;)")
    return cleaned.casefold() or None


def title_similarity(a: str, b: str) -> float:
    na, nb = normalize(a), normalize(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    seq_ratio = SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    jaccard = len(ta & tb) / len(ta | tb)
    return max(seq_ratio, jaccard)


class FakeAcademic:
    records = [
        Record(
            "Vaswani, A., Shazeer, N.",
            2017,
            "Attention is all you need",
            "Advances in Neural Information Processing Systems",
            "https://arxiv.org/abs/1706.03762",
            doi="10.48550/arxiv.1706.03762",
        ),
        Record(
            "Devlin, J., Chang, M.",
            2019,
            "BERT: Pre-training of deep bidirectional transformers for language understanding",
            "Proceedings of NAACL-HLT",
            "https://aclanthology.org/N19-1423/",
            doi="10.18653/v1/n19-1423",
        ),
    ]

    def find(self, citation: Citation) -> Record | None:
        wanted_doi = clean_doi(citation.doi)
        if wanted_doi:
            for r in self.records:
                if clean_doi(r.doi) == wanted_doi:
                    return Record(
                        authors=r.authors, year=r.year, title=r.title,
                        venue=r.venue, url=r.url, doi=r.doi, matched_by="doi",
                    )
        wanted_title = normalize(citation.title)
        for r in self.records:
            if normalize(r.title) == wanted_title:
                return Record(
                    authors=r.authors, year=r.year, title=r.title,
                    venue=r.venue, url=r.url, doi=r.doi, matched_by="title",
                )
        return None


class CrossRefAcademic:
    """Adapter tra cứu CrossRef REST API: ưu tiên DOI trước, không thấy mới tra theo tiêu đề."""

    _BASE_URL = "https://api.crossref.org/works"

    def __init__(
        self,
        mailto: str | None = None,
        timeout: float = 15.0,
        max_retries: int = 2,
        base_delay: float = 0.5,
        title_threshold: float = 0.85,
        client: httpx.Client | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ):
        self._mailto = mailto
        self._timeout = timeout
        self._max_retries = max_retries
        self._base_delay = base_delay
        self._title_threshold = title_threshold
        self._client = client
        self._sleep = sleep_fn

    def _headers(self) -> dict[str, str]:
        ua = "VeriCite/1.0"
        if self._mailto:
            ua += f" (mailto:{self._mailto})"
        return {"User-Agent": ua, "Accept": "application/json"}

    def _get_json(self, url: str, params: dict | None = None) -> dict | None:
        client = self._client or httpx.Client(timeout=self._timeout)
        close_after = self._client is None
        try:
            last_error: str = "Lỗi kết nối tới CrossRef"
            for attempt in range(self._max_retries + 1):
                try:
                    resp = client.get(url, params=params, headers=self._headers())
                    if resp.status_code == 404:
                        return None
                    if resp.status_code in RETRYABLE_STATUS_CODES:
                        last_error = f"CrossRef trả HTTP {resp.status_code}"
                        if attempt < self._max_retries:
                            self._sleep(self._base_delay * (2 ** attempt))
                            continue
                        raise AcademicLookupError(last_error)
                    if resp.status_code >= 400:
                        raise AcademicLookupError(f"CrossRef trả lỗi HTTP {resp.status_code}")
                    return resp.json()
                except (httpx.TimeoutException, httpx.RequestError) as exc:
                    last_error = f"Lỗi mạng hoặc quá thời gian chờ CrossRef: {exc}"
                    if attempt < self._max_retries:
                        self._sleep(self._base_delay * (2 ** attempt))
                        continue
                    raise AcademicLookupError(last_error) from exc
            raise AcademicLookupError(last_error)
        finally:
            if close_after:
                client.close()

    @staticmethod
    def _parse_year(item: dict) -> int | None:
        for field in ("published-print", "published-online", "published", "issued", "created"):
            parts = (item.get(field) or {}).get("date-parts")
            if parts and parts[0] and isinstance(parts[0][0], int):
                return parts[0][0]
        return None

    @staticmethod
    def _parse_authors(item: dict) -> str:
        formatted = []
        for author in item.get("author") or []:
            family = (author.get("family") or "").strip()
            given = (author.get("given") or "").strip()
            if family and given:
                formatted.append(f"{family}, {given}")
            elif family:
                formatted.append(family)
            elif author.get("name"):
                formatted.append(str(author["name"]).strip())
        return ", ".join(formatted)

    @classmethod
    def _to_record(cls, item: dict, matched_by: str) -> Record:
        titles = item.get("title") or []
        title = str(titles[0]).strip() if titles else ""
        subtitles = item.get("subtitle") or []
        if title and subtitles:  # CrossRef tách "MapReduce" và "Simplified data processing on large clusters"
            title = f"{title}: {str(subtitles[0]).strip()}"
        venues = item.get("container-title") or item.get("short-container-title") or []
        venue = str(venues[0]).strip() if venues else str(item.get("publisher") or "").strip()
        doi = clean_doi(item.get("DOI"))
        url = f"https://doi.org/{doi}" if doi else str(item.get("URL") or "").strip()
        return Record(
            authors=cls._parse_authors(item),
            year=cls._parse_year(item),
            title=title,
            venue=venue,
            url=url,
            doi=doi,
            matched_by=matched_by,
        )

    def find(self, citation: Citation) -> Record | None:
        # 1. Ưu tiên tra trực tiếp theo DOI nếu trích dẫn có DOI
        doi = clean_doi(citation.doi)
        if doi:
            data = self._get_json(f"{self._BASE_URL}/{quote(doi, safe='/')}")
            if data and isinstance(data.get("message"), dict):
                return self._to_record(data["message"], matched_by="doi")

        # 2. Nếu không có DOI hoặc DOI trả 404 → tra theo tiêu đề
        if not citation.title or not citation.title.strip():
            return None
        params = {"query.title": citation.title.strip(), "rows": 10}
        surname = _first_surname(citation.authors)
        if surname:
            params["query.author"] = surname
        data = self._get_json(self._BASE_URL, params=params)
        items = (data or {}).get("message", {}).get("items") or []
        # Nhiều bài trùng tiêu đề (vd. "Attention is all you need"): trong các bài đạt ngưỡng tiêu đề,
        # ưu tiên bài khớp họ tác giả đầu, rồi khớp năm, rồi tiêu đề giống nhất
        best_key, best_record = None, None
        for item in items:
            record = self._to_record(item, matched_by="title")
            plain = str((item.get("title") or [""])[0])
            score = max(title_similarity(citation.title, record.title), title_similarity(citation.title, plain))
            if not record.title or score < self._title_threshold:
                continue
            author_ok = bool(surname) and surname == _first_surname(record.authors)
            year_ok = citation.year is not None and citation.year == record.year
            key = (author_ok, year_ok, score)
            if best_key is None or key > best_key:
                best_key, best_record = key, record
        return best_record


def get_academic():
    backend = (os.environ.get("ACADEMIC_BACKEND") or settings.academic_backend or "crossref").strip().lower()
    if backend == "fake":
        return FakeAcademic()
    # Khi chạy pytest mà không ép bật ACADEMIC_BACKEND=crossref thì dùng bản giả để test không cần mạng
    if os.environ.get("PYTEST_CURRENT_TEST") and "ACADEMIC_BACKEND" not in os.environ:
        return FakeAcademic()
    return CrossRefAcademic(
        mailto=settings.crossref_mailto,
        timeout=settings.external_timeout_seconds,
    )
