"""CSDL học thuật: bản giả cho test; bản thật gồm CrossRef, Semantic Scholar, OpenAlex kèm đệm Redis `acad:*`."""
import json
import os
import re
import time
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from typing import Callable, Protocol
from urllib.parse import quote

import httpx

from app.adapters.llm import Citation
from app.core.config import settings
from app.core.security import sha256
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
    source: str = "crossref"


class CacheStore(Protocol):
    def get(self, key: str) -> str | bytes | None: ...
    def setex(self, key: str, ttl_seconds: int, value: str) -> object: ...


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


def build_cache_key(citation: Citation) -> str | None:
    """Sinh khóa Redis chuẩn PA03 Mục 4.2.5: `acad:doi:{sha256}` hoặc `acad:query:{sha256}`."""
    doi = clean_doi(citation.doi)
    if doi:
        return f"acad:doi:{sha256(doi)}"
    norm_title = normalize(citation.title or "")
    if norm_title:
        surname = _first_surname(citation.authors)
        return f"acad:query:{sha256(f'{norm_title}|{surname}|{citation.year or ""}')}"
    return None


class FakeAcademic:
    records = [
        Record(
            "Vaswani, A., Shazeer, N.",
            2017,
            "Attention is all you need",
            "Advances in Neural Information Processing Systems",
            "https://arxiv.org/abs/1706.03762",
            doi="10.48550/arxiv.1706.03762",
            source="fake",
        ),
        Record(
            "Devlin, J., Chang, M.",
            2019,
            "BERT: Pre-training of deep bidirectional transformers for language understanding",
            "Proceedings of NAACL-HLT",
            "https://aclanthology.org/N19-1423/",
            doi="10.18653/v1/n19-1423",
            source="fake",
        ),
    ]

    def find(self, citation: Citation) -> Record | None:
        wanted_doi = clean_doi(citation.doi)
        if wanted_doi:
            for r in self.records:
                if clean_doi(r.doi) == wanted_doi:
                    return Record(
                        authors=r.authors, year=r.year, title=r.title,
                        venue=r.venue, url=r.url, doi=r.doi, matched_by="doi", source="fake",
                    )
        wanted_title = normalize(citation.title)
        for r in self.records:
            if normalize(r.title) == wanted_title:
                return Record(
                    authors=r.authors, year=r.year, title=r.title,
                    venue=r.venue, url=r.url, doi=r.doi, matched_by="title", source="fake",
                )
        return None


class _HttpAcademicAdapter:
    """Lớp nền dùng chung cơ chế gọi HTTP + thử lại giãn cách mũ cho các CSDL học thuật."""

    provider_name = "academic"

    def __init__(
        self,
        timeout: float = 15.0,
        max_retries: int = 2,
        base_delay: float = 0.5,
        title_threshold: float = 0.85,
        client: httpx.Client | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ):
        self._timeout = timeout
        self._max_retries = max_retries
        self._base_delay = base_delay
        self._title_threshold = title_threshold
        self._client = client
        self._sleep = sleep_fn

    def _headers(self) -> dict[str, str]:
        return {"User-Agent": "VeriCite/1.0", "Accept": "application/json"}

    def _get_json(self, url: str, params: dict | None = None) -> dict | None:
        client = self._client or httpx.Client(timeout=self._timeout)
        close_after = self._client is None
        try:
            last_error = f"Lỗi kết nối tới {self.provider_name}"
            for attempt in range(self._max_retries + 1):
                try:
                    resp = client.get(url, params=params, headers=self._headers())
                    if resp.status_code == 404:
                        return None
                    if resp.status_code in RETRYABLE_STATUS_CODES:
                        last_error = f"{self.provider_name} trả HTTP {resp.status_code}"
                        if attempt < self._max_retries:
                            self._sleep(self._base_delay * (2 ** attempt))
                            continue
                        raise AcademicLookupError(last_error)
                    if resp.status_code >= 400:
                        raise AcademicLookupError(f"{self.provider_name} trả lỗi HTTP {resp.status_code}")
                    return resp.json()
                except (httpx.TimeoutException, httpx.RequestError) as exc:
                    last_error = f"Lỗi mạng hoặc quá thời gian chờ {self.provider_name}: {exc}"
                    if attempt < self._max_retries:
                        self._sleep(self._base_delay * (2 ** attempt))
                        continue
                    raise AcademicLookupError(last_error) from exc
            raise AcademicLookupError(last_error)
        finally:
            if close_after:
                client.close()


class CrossRefAcademic(_HttpAcademicAdapter):
    """Adapter tra cứu CrossRef REST API: ưu tiên DOI trước, không thấy mới tra theo tiêu đề."""

    provider_name = "CrossRef"
    _BASE_URL = "https://api.crossref.org/works"

    def __init__(self, mailto: str | None = None, **kwargs):
        super().__init__(**kwargs)
        self._mailto = mailto

    def _headers(self) -> dict[str, str]:
        ua = f"VeriCite/1.0 (mailto:{self._mailto})" if self._mailto else "VeriCite/1.0"
        return {"User-Agent": ua, "Accept": "application/json"}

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
            source="crossref",
        )

    def find(self, citation: Citation) -> Record | None:
        doi = clean_doi(citation.doi)
        if doi:
            data = self._get_json(f"{self._BASE_URL}/{quote(doi, safe='/')}")
            if data and isinstance(data.get("message"), dict):
                return self._to_record(data["message"], matched_by="doi")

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


class SemanticScholarAcademic(_HttpAcademicAdapter):
    """Adapter tra cứu Semantic Scholar Academic Graph API (DOI trước, sau đó tiêu đề)."""

    provider_name = "Semantic Scholar"
    _BASE_URL = "https://api.semanticscholar.org/graph/v1/paper"
    _FIELDS = "title,authors,year,venue,externalIds,url"

    def __init__(self, api_key: str | None = None, **kwargs):
        super().__init__(**kwargs)
        self._api_key = api_key

    def _headers(self) -> dict[str, str]:
        headers = super()._headers()
        if self._api_key:
            headers["x-api-key"] = self._api_key
        return headers

    @staticmethod
    def _to_record(item: dict, matched_by: str) -> Record:
        # "; " vì tên ở dạng "Tên Họ": nối bằng dấu phẩy sẽ bị đọc như "Họ, Tên" của CrossRef
        authors = "; ".join(str(a.get("name", "")).strip() for a in (item.get("authors") or []) if a.get("name"))
        ext_ids = item.get("externalIds") or {}
        doi = clean_doi(ext_ids.get("DOI"))
        url = f"https://doi.org/{doi}" if doi else str(item.get("url") or "").strip()
        year = item.get("year") if isinstance(item.get("year"), int) else None
        return Record(
            authors=authors,
            year=year,
            title=str(item.get("title") or "").strip(),
            venue=str(item.get("venue") or "").strip(),
            url=url,
            doi=doi,
            matched_by=matched_by,
            source="semantic_scholar",
        )

    def find(self, citation: Citation) -> Record | None:
        doi = clean_doi(citation.doi)
        if doi:
            data = self._get_json(f"{self._BASE_URL}/DOI:{quote(doi, safe='/')}", params={"fields": self._FIELDS})
            if data and data.get("title"):
                return self._to_record(data, matched_by="doi")

        if not citation.title or not citation.title.strip():
            return None
        data = self._get_json(
            f"{self._BASE_URL}/search",
            params={"query": citation.title.strip(), "limit": 10, "fields": self._FIELDS},
        )
        items = (data or {}).get("data") or []
        surname = _first_surname(citation.authors)
        best_key, best_record = None, None
        for item in items:
            record = self._to_record(item, matched_by="title")
            if not record.title:
                continue
            score = title_similarity(citation.title, record.title)
            if score < self._title_threshold:
                continue
            author_ok = bool(surname) and surname == _first_surname(record.authors)
            year_ok = citation.year is not None and citation.year == record.year
            key = (author_ok, year_ok, score)
            if best_key is None or key > best_key:
                best_key, best_record = key, record
        return best_record


class OpenAlexAcademic(_HttpAcademicAdapter):
    """Adapter tra cứu OpenAlex Works API (DOI trước, sau đó tiêu đề)."""

    provider_name = "OpenAlex"
    _BASE_URL = "https://api.openalex.org/works"

    def __init__(self, mailto: str | None = None, api_key: str | None = None, **kwargs):
        super().__init__(**kwargs)
        self._mailto = mailto
        self._api_key = api_key

    def _with_mailto(self, params: dict | None = None) -> dict:
        out = dict(params or {})
        if self._mailto:
            out["mailto"] = self._mailto
        if self._api_key:  # không có khóa: hạn mức miễn phí theo ngày, dùng chung theo IP (~100 lượt tìm)
            out["api_key"] = self._api_key
        return out

    @staticmethod
    def _to_record(item: dict, matched_by: str) -> Record:
        authors = "; ".join(
            str((a.get("author") or {}).get("display_name") or "").strip()
            for a in (item.get("authorships") or [])
            if (a.get("author") or {}).get("display_name")
        )
        primary = item.get("primary_location") or {}
        source_obj = primary.get("source") or {}
        venue = str(source_obj.get("display_name") or "").strip()
        doi = clean_doi(item.get("doi"))
        url = f"https://doi.org/{doi}" if doi else str(item.get("id") or "").strip()
        year = item.get("publication_year") if isinstance(item.get("publication_year"), int) else None
        return Record(
            authors=authors,
            year=year,
            title=str(item.get("display_name") or item.get("title") or "").strip(),
            venue=venue,
            url=url,
            doi=doi,
            matched_by=matched_by,
            source="openalex",
        )

    def find(self, citation: Citation) -> Record | None:
        doi = clean_doi(citation.doi)
        if doi:
            doi_url = quote(f"https://doi.org/{doi}", safe=":/")
            data = self._get_json(f"{self._BASE_URL}/{doi_url}", params=self._with_mailto())
            if data and (data.get("display_name") or data.get("title")):
                return self._to_record(data, matched_by="doi")

        if not citation.title or not citation.title.strip():
            return None
        data = self._get_json(
            self._BASE_URL,
            params=self._with_mailto({"search": citation.title.strip(), "per-page": 10}),
        )
        items = (data or {}).get("results") or []
        surname = _first_surname(citation.authors)
        best_key, best_record = None, None
        for item in items:
            record = self._to_record(item, matched_by="title")
            if not record.title:
                continue
            score = title_similarity(citation.title, record.title)
            if score < self._title_threshold:
                continue
            author_ok = bool(surname) and surname == _first_surname(record.authors)
            year_ok = citation.year is not None and citation.year == record.year
            key = (author_ok, year_ok, score)
            if best_key is None or key > best_key:
                best_key, best_record = key, record
        return best_record


def _agreement(citation: Citation, record: Record) -> tuple[bool, bool]:
    """(năm khớp, họ tác giả đầu khớp); thiếu dữ liệu ở một bên thì coi là khớp."""
    year_ok = citation.year is None or record.year is None or citation.year == record.year
    a, b = _first_surname(citation.authors), _first_surname(record.authors)
    return year_ok, not a or not b or a == b


class CachedMultiAcademic:
    """Tra cứu nối tiếp nhiều CSDL (CrossRef → Semantic Scholar → OpenAlex) có bộ đệm Redis `acad:*` (GĐ-04).

    - Tìm thấy: lưu cache TTL 7 ngày (`604800s`).
    - Không tìm thấy ở mọi nguồn (không lỗi mạng): lưu cache ngắn 24 giờ (`86400s`).
    - Lỗi mạng/429/503/timeout: KHÔNG lưu cache; nếu không nguồn nào tìm thấy và có ít nhất 1 nguồn lỗi -> ném AcademicLookupError.
    """

    def __init__(
        self,
        providers: list,
        cache: CacheStore | None = None,
        found_ttl: int = 604800,
        not_found_ttl: int = 86400,
    ):
        self._providers = providers
        self._cache = cache
        self._found_ttl = found_ttl
        self._not_found_ttl = not_found_ttl

    def _read_cache(self, key: str) -> tuple[bool, Record | None]:
        if self._cache is None:
            return False, None
        try:
            raw = self._cache.get(key)
        except Exception:
            return False, None
        if raw is None:
            return False, None
        try:
            payload = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
            if not payload.get("found"):
                return True, None
            return True, Record(**payload["record"])
        except Exception:
            return False, None

    def _write_cache(self, key: str, record: Record | None) -> None:
        if self._cache is None:
            return
        try:
            if record is not None:
                payload = json.dumps({"found": True, "record": asdict(record)}, ensure_ascii=False)
                self._cache.setex(key, self._found_ttl, payload)
            else:
                payload = json.dumps({"found": False})
                self._cache.setex(key, self._not_found_ttl, payload)
        except Exception:
            # Lỗi Redis không được làm hỏng luồng kiểm chứng
            return

    def find(self, citation: Citation) -> Record | None:
        cache_key = build_cache_key(citation)
        if cache_key:
            hit, cached_record = self._read_cache(cache_key)
            if hit:
                return cached_record

        had_error = primary_error = False
        last_exc: AcademicLookupError | None = None
        candidates: list[Record] = []
        for index, provider in enumerate(self._providers):
            try:
                record = provider.find(citation)
            except AcademicLookupError as exc:
                had_error, last_exc = True, exc
                primary_error = primary_error or index == 0
                continue
            if record is None:
                continue
            # DOI là căn cứ chắc chắn; bản ghi theo tiêu đề khớp năm và tác giả đầu thì dừng.
            # Còn lệch (thường là bản đăng lại, bản preprint) thì tra tiếp nguồn sau rồi chọn bản khớp nhất.
            if record.matched_by == "doi" or _agreement(citation, record) == (True, True):
                if cache_key:
                    self._write_cache(cache_key, record)
                return record
            candidates.append(record)

        if candidates:
            best = max(candidates, key=lambda r: _agreement(citation, r))  # max giữ bản đầu khi bằng điểm
            if cache_key:
                self._write_cache(cache_key, best)
            return best

        # Nguồn chính (CrossRef) lỗi: chưa tra được, không kết luận (NFR-08). Chỉ nguồn phụ lỗi (OpenAlex hết
        # hạn mức miễn phí theo ngày, Semantic Scholar 429) thì vẫn là "không tìm thấy" nhưng không ghi đệm.
        if primary_error:
            raise last_exc or AcademicLookupError("Không thể tra cứu CSDL học thuật.")
        if had_error:
            return None

        if cache_key:
            self._write_cache(cache_key, None)
        return None


def _build_redis_cache() -> CacheStore | None:
    redis_url = (settings.redis_url or os.environ.get("REDIS_URL") or "").strip()
    if not redis_url:
        return None
    try:
        import redis
        return redis.Redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
    except Exception:
        return None


def get_academic():
    backend = (os.environ.get("ACADEMIC_BACKEND") or settings.academic_backend or "multi").strip().lower()
    if backend == "fake":
        return FakeAcademic()
    if os.environ.get("PYTEST_CURRENT_TEST") and "ACADEMIC_BACKEND" not in os.environ:
        return FakeAcademic()

    timeout = settings.external_timeout_seconds
    crossref = CrossRefAcademic(mailto=settings.crossref_mailto, timeout=timeout)
    if backend == "crossref":
        return CachedMultiAcademic(
            providers=[crossref],
            cache=_build_redis_cache(),
            found_ttl=settings.academic_cache_ttl_seconds,
            not_found_ttl=settings.academic_not_found_ttl_seconds,
        )

    openalex = OpenAlexAcademic(mailto=settings.crossref_mailto, api_key=settings.openalex_api_key, timeout=timeout)
    providers = [crossref, openalex]
    # Không có khóa thì Semantic Scholar gần như luôn trả 429; lỗi đó làm mọi trích dẫn bịa thành
    # "không tra cứu được" thay vì "không tìm thấy" (TC16). Chỉ dùng khi có khóa.
    if settings.semantic_scholar_api_key:
        providers.insert(1, SemanticScholarAcademic(api_key=settings.semantic_scholar_api_key, timeout=timeout))
    return CachedMultiAcademic(
        providers=providers,
        cache=_build_redis_cache(),
        found_ttl=settings.academic_cache_ttl_seconds,
        not_found_ttl=settings.academic_not_found_ttl_seconds,
    )
