"""Unit test Ưu tiên 2: Semantic Scholar, OpenAlex, fallback đa nguồn & bộ đệm Redis `acad:*` (TC14, TC37)."""
import httpx

from app.adapters.academic import (
    AcademicLookupError,
    CachedMultiAcademic,
    CrossRefAcademic,
    OpenAlexAcademic,
    SemanticScholarAcademic,
    build_cache_key,
)
from app.adapters.llm import Citation
from app.db.models import VerificationLabelEnum as Label
from app.db.session import SessionLocal
from app.pipeline import layer1


class InMemoryRedisStub:
    """Giả lập Redis (get / setex) để kiểm chứng khóa `acad:*` và TTL trong pytest không cần server Redis."""

    def __init__(self):
        self.data: dict[str, str] = {}
        self.ttls: dict[str, int] = {}

    def get(self, key: str) -> str | None:
        return self.data.get(key)

    def setex(self, key: str, ttl_seconds: int, value: str) -> bool:
        self.data[key] = value
        self.ttls[key] = ttl_seconds
        return True


S2_PAPER = {
    "title": "Attention Is All You Need",
    "authors": [{"name": "Ashish Vaswani"}, {"name": "Noam Shazeer"}],
    "year": 2017,
    "venue": "Advances in Neural Information Processing Systems",
    "externalIds": {"DOI": "10.48550/arXiv.1706.03762"},
    "url": "https://www.semanticscholar.org/paper/204e3073870fae3d05bcbc2f6a8e263d9b72e776",
}

OPENALEX_WORK = {
    "id": "https://openalex.org/W2963403868",
    "doi": "https://doi.org/10.18653/v1/n19-1423",
    "display_name": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
    "publication_year": 2019,
    "authorships": [
        {"author": {"display_name": "Jacob Devlin"}},
        {"author": {"display_name": "Ming-Wei Chang"}},
    ],
    "primary_location": {"source": {"display_name": "Proceedings of NAACL-HLT"}},
}


def test_semantic_scholar_adapter_doi_and_title_and_layer1():
    """TC14: Semantic Scholar tra DOI trước, sau đó tiêu đề; Layer 1 gán Đã xác minh."""
    def handler(request: httpx.Request) -> httpx.Response:
        if "/paper/DOI:10.48550/arxiv.1706.03762" in request.url.path:
            return httpx.Response(200, json=S2_PAPER)
        if request.url.path.endswith("/paper/search"):
            return httpx.Response(200, json={"data": [S2_PAPER]})
        return httpx.Response(404)

    s2 = SemanticScholarAcademic(client=httpx.Client(transport=httpx.MockTransport(handler)), sleep_fn=lambda _: None)

    c_doi = Citation(
        raw_text="Vaswani, A. (2017). Attention Is All You Need. NeurIPS.",
        authors="Vaswani, A., Shazeer, N.",
        year=2017,
        title="Attention Is All You Need",
        venue="Advances in Neural Information Processing Systems",
        doi="10.48550/arXiv.1706.03762",
    )
    with SessionLocal() as db:
        v = layer1.verify(db, s2, c_doi)
    assert (v.label, v.reason_code) == (Label.VERIFIED, "L1-KHOP-CSDL")
    assert v.source_url == "https://doi.org/10.48550/arxiv.1706.03762"

    c_title = Citation("raw", "A. Vaswani and N. Shazeer", 2017, "Attention Is All You Need", "Advances in Neural Information Processing Systems", None)
    rec = s2.find(c_title)
    assert rec is not None and rec.source == "semantic_scholar" and rec.year == 2017


def test_openalex_adapter_doi_and_title_and_layer1():
    """TC14: OpenAlex tra DOI trước, sau đó tiêu đề; Layer 1 phát hiện sai năm 2018 != 2019."""
    def handler(request: httpx.Request) -> httpx.Response:
        if "10.18653/v1/n19-1423" in request.url.path:
            return httpx.Response(200, json=OPENALEX_WORK)
        if request.url.path == "/works":
            return httpx.Response(200, json={"results": [OPENALEX_WORK]})
        return httpx.Response(404)

    oa = OpenAlexAcademic(client=httpx.Client(transport=httpx.MockTransport(handler)), sleep_fn=lambda _: None)
    c_real = Citation(
        raw_text="Devlin, J. (2019). BERT.",
        authors="Devlin, J., Chang, M.",
        year=2019,
        title="BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        venue="Proceedings of NAACL-HLT",
        doi="10.18653/v1/n19-1423",
    )
    c_bad_year = Citation(
        raw_text="Devlin, J. (2018). BERT.",
        authors="Devlin, J., Chang, M.",
        year=2018,
        title="BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        venue="Proceedings of NAACL-HLT",
        doi=None,
    )
    with SessionLocal() as db:
        v_ok = layer1.verify(db, oa, c_real)
        v_bad = layer1.verify(db, oa, c_bad_year)
    assert (v_ok.label, v_ok.reason_code) == (Label.VERIFIED, "L1-KHOP-CSDL")
    assert (v_bad.label, v_bad.reason_code) == (Label.CONFLICTED, "L1-SAI-TRUONG")


def test_cached_multi_academic_fallback_and_7day_cache_hit_tc37():
    """TC14 & TC37: CrossRef không có -> fallback Semantic Scholar -> cache `acad:*` 7 ngày; lần 2 = 0 lời gọi HTTP."""
    calls = {"crossref": 0, "s2": 0, "openalex": 0}

    def cr_handler(request: httpx.Request) -> httpx.Response:
        calls["crossref"] += 1
        return httpx.Response(200, json={"message": {"items": []}})

    def s2_handler(request: httpx.Request) -> httpx.Response:
        calls["s2"] += 1
        return httpx.Response(200, json={"data": [S2_PAPER]})

    def oa_handler(request: httpx.Request) -> httpx.Response:
        calls["openalex"] += 1
        return httpx.Response(200, json={"results": []})

    cache = InMemoryRedisStub()
    multi = CachedMultiAcademic(
        providers=[
            CrossRefAcademic(client=httpx.Client(transport=httpx.MockTransport(cr_handler)), sleep_fn=lambda _: None),
            SemanticScholarAcademic(client=httpx.Client(transport=httpx.MockTransport(s2_handler)), sleep_fn=lambda _: None),
            OpenAlexAcademic(client=httpx.Client(transport=httpx.MockTransport(oa_handler)), sleep_fn=lambda _: None),
        ],
        cache=cache,
        found_ttl=604800,
        not_found_ttl=86400,
    )

    c = Citation("raw", "Vaswani, A.", 2017, "Attention Is All You Need", "Advances in Neural Information Processing Systems", None)
    key = build_cache_key(c)
    assert key is not None and key.startswith("acad:query:")

    # Lần 1: CrossRef (0 kq) -> S2 (khớp) -> dừng ngay, không gọi OpenAlex, lưu cache TTL 7 ngày
    r1 = multi.find(c)
    assert r1 is not None and r1.source == "semantic_scholar"
    assert calls == {"crossref": 1, "s2": 1, "openalex": 0}
    assert cache.ttls[key] == 604800

    # Lần 2 (TC37): đọc từ cache Redis, phát sinh 0 lệnh gọi HTTP mới
    r2 = multi.find(c)
    assert r2 == r1
    assert calls == {"crossref": 1, "s2": 1, "openalex": 0}


def test_cached_multi_academic_not_found_24h_and_never_caches_network_error():
    """GĐ-04 & NFR-08: không tìm thấy -> cache 24h (86400s); có lỗi mạng 503 -> KHÔNG cache và trả L1-KHONG-TRA-CUU."""
    cache = InMemoryRedisStub()

    # Trường hợp 1: Cả 3 nguồn phản hồi 200 nhưng đều không có bài -> cache 24h
    empty_calls = {"n": 0}

    def empty_cr(request: httpx.Request) -> httpx.Response:
        empty_calls["n"] += 1
        return httpx.Response(200, json={"message": {"items": []}})

    def empty_s2(request: httpx.Request) -> httpx.Response:
        empty_calls["n"] += 1
        return httpx.Response(200, json={"data": []})

    def empty_oa(request: httpx.Request) -> httpx.Response:
        empty_calls["n"] += 1
        return httpx.Response(200, json={"results": []})

    multi_empty = CachedMultiAcademic(
        providers=[
            CrossRefAcademic(client=httpx.Client(transport=httpx.MockTransport(empty_cr)), sleep_fn=lambda _: None),
            SemanticScholarAcademic(client=httpx.Client(transport=httpx.MockTransport(empty_s2)), sleep_fn=lambda _: None),
            OpenAlexAcademic(client=httpx.Client(transport=httpx.MockTransport(empty_oa)), sleep_fn=lambda _: None),
        ],
        cache=cache,
    )
    c_fake = Citation("raw", "Tran, T. H.", 2022, "Nonexistent Paper XYZ 9999", None, None)
    assert multi_empty.find(c_fake) is None
    assert empty_calls["n"] == 3
    key_fake = build_cache_key(c_fake)
    assert cache.ttls[key_fake] == 86400
    # Lần 2 đọc từ cache 24h -> không gọi lại mạng
    assert multi_empty.find(c_fake) is None
    assert empty_calls["n"] == 3

    # Trường hợp 2: 1 nguồn lỗi 503, nguồn khác không thấy -> KHÔNG ghi cache và Layer 1 trả L1-KHONG-TRA-CUU
    def err_503(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    multi_err = CachedMultiAcademic(
        providers=[
            CrossRefAcademic(client=httpx.Client(transport=httpx.MockTransport(err_503)), sleep_fn=lambda _: None),
            OpenAlexAcademic(client=httpx.Client(transport=httpx.MockTransport(empty_oa)), sleep_fn=lambda _: None),
        ],
        cache=cache,
    )
    c_err = Citation("raw", "Nguyen, A.", 2024, "Another Paper During Outage", None, None)
    key_err = build_cache_key(c_err)
    with SessionLocal() as db:
        v = layer1.verify(db, multi_err, c_err)
    assert (v.label, v.reason_code) == (Label.UNVERIFIED, "L1-KHONG-TRA-CUU")
    assert key_err not in cache.data  # tuyệt đối không cache lỗi mạng


def test_cached_multi_academic_recovers_via_openalex_when_crossref_fails():
    """Chịu lỗi chéo: CrossRef lỗi 503 nhưng OpenAlex tìm thấy -> vẫn VERIFIED và cache 7 ngày."""
    cache = InMemoryRedisStub()

    def err_503(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    def oa_ok(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"results": [OPENALEX_WORK]})

    multi = CachedMultiAcademic(
        providers=[
            CrossRefAcademic(client=httpx.Client(transport=httpx.MockTransport(err_503)), sleep_fn=lambda _: None),
            OpenAlexAcademic(client=httpx.Client(transport=httpx.MockTransport(oa_ok)), sleep_fn=lambda _: None),
        ],
        cache=cache,
    )
    c = Citation(
        "raw",
        "Devlin, J., Chang, M.",
        2019,
        "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "Proceedings of NAACL-HLT",
        None,
    )
    with SessionLocal() as db:
        v = layer1.verify(db, multi, c)
    assert (v.label, v.reason_code) == (Label.VERIFIED, "L1-KHOP-CSDL")
    assert cache.ttls[build_cache_key(c)] == 604800


def test_cache_key_separates_years_for_same_title_and_author():
    """Hai bài cùng tiêu đề, cùng tác giả, khác năm: bản đệm của năm này không được trả cho năm kia."""
    papers = [{**S2_PAPER, "year": year, "externalIds": {}} for year in (2018, 2020)]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"data": papers})

    multi = CachedMultiAcademic(
        providers=[SemanticScholarAcademic(client=httpx.Client(transport=httpx.MockTransport(handler)), sleep_fn=lambda _: None)],
        cache=InMemoryRedisStub(),
    )
    for year in (2018, 2020):
        found = multi.find(Citation("raw", "Vaswani, A.", year, "Attention Is All You Need", None, None))
        assert found is not None and found.year == year
