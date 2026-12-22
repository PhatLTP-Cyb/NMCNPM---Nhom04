"""Lớp 1: so nơi đăng theo tên viết tắt, và bản ghi trùng tiêu đề lệch nhiều trường (kết quả chạy TC35 với CrossRef thật)."""
from app.adapters.academic import Record
from app.adapters.llm import Citation
from app.pipeline.layer1 import _venue_matches, verify


class NoDb:
    def scalar(self, *a, **k):
        return None


class OneRecord:
    def __init__(self, record):
        self.record = record

    def find(self, citation):
        return self.record


def cite(year=2014, venue="Advances in Neural Information Processing Systems"):
    return Citation(raw_text="x", authors="Goodfellow, I., Pouget-Abadie, J.", year=year,
                    title="Generative adversarial nets", venue=venue, doi=None)


def test_venue_acronyms_and_keywords():
    assert _venue_matches("NeurIPS", "Advances in Neural Information Processing Systems")
    assert _venue_matches("Proceedings of NAACL-HLT", "Proceedings of the 2019 Conference of the North American "
                          "Chapter of the Association for Computational Linguistics: Human Language Technologies")
    assert _venue_matches("EMNLP", "Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing")
    assert not _venue_matches("Nature", "Advances in Neural Information Processing Systems")
    assert not _venue_matches("ICML", "Advances in Neural Information Processing Systems")


def test_reprint_found_by_title_is_unverified_not_conflicted():
    reprint = Record("Goodfellow, Ian", 2020, "Generative adversarial networks", "Communications of the ACM",
                     "https://doi.org/10.1145/3422622", matched_by="title")
    v = verify(NoDb(), OneRecord(reprint), cite())
    assert (v.label.value, v.reason_code) == ("unverified", "L1-KHONG-TIM-THAY")


def test_single_wrong_field_is_still_conflicted():
    original = Record("Goodfellow, Ian, Pouget-Abadie, Jean", 2014, "Generative adversarial nets",
                      "Advances in Neural Information Processing Systems", "https://example.org", matched_by="title")
    v = verify(NoDb(), OneRecord(original), cite(year=2016))
    assert (v.label.value, v.reason_code) == ("conflicted", "L1-SAI-TRUONG")
    assert "ghi 2016, bản gốc 2014" in v.reason_text


def test_wrong_coauthors_with_correct_doi_is_conflicted():
    """TC35 TD-014: DOI và tác giả đầu đúng nhưng đồng tác giả bịa (Ng, Schmidhuber thay Bengio, Hinton)."""
    rec = Record("LeCun, Yann, Bengio, Yoshua, Hinton, Geoffrey", 2015, "Deep learning", "Nature",
                 "https://doi.org/10.1038/nature14539", doi="10.1038/nature14539", matched_by="doi")
    c = Citation(raw_text="x", authors="LeCun, Y., Ng, A. Y., & Schmidhuber, J.", year=2015,
                 title="Deep learning", venue="Nature", doi="10.1038/nature14539")
    v = verify(NoDb(), OneRecord(rec), c)
    assert (v.label.value, v.reason_code) == ("conflicted", "L1-SAI-TRUONG")
    assert "đồng tác giả" in v.reason_text and "ng" in v.reason_text


def test_coauthor_check_ignores_diacritics_and_name_order():
    rec = Record("An Van Nguyen; Binh Thi Tran", 2020, "T", "V", "u", matched_by="title")
    c = Citation(raw_text="x", authors="Nguyễn, V. A., & Trần, T. B.", year=2020, title="T", venue="V", doi=None)
    assert verify(NoDb(), OneRecord(rec), c).label.value == "verified"


def test_multi_keeps_looking_when_first_record_is_a_reprint():
    """TC35 TD-001: CrossRef trả bản in lại 2025, OpenAlex có bản 2017 đúng -> chọn bản khớp."""
    from app.adapters.academic import CachedMultiAcademic

    class P:
        def __init__(self, rec):
            self.rec = rec

        def find(self, c):
            return self.rec

    reprint = Record("Vaswani, Ashish", 2025, "Attention Is All You Need", "Shenzhen Academy", "u1")
    original = Record("Ashish Vaswani; Noam Shazeer", 2017, "Attention Is All You Need", "NeurIPS", "u2")
    c = Citation(raw_text="x", authors="Vaswani, A., & Shazeer, N.", year=2017,
                 title="Attention is all you need", venue="NeurIPS", doi=None)
    assert CachedMultiAcademic([P(reprint), P(original)]).find(c) is original
    assert CachedMultiAcademic([P(reprint), P(None)]).find(c) is reprint


def test_secondary_source_error_is_not_found_but_primary_error_is_lookup_failure():
    """OpenAlex hết hạn mức miễn phí trong ngày không được biến mọi trích dẫn bịa thành 'không tra cứu được' (TC16)."""
    import pytest

    from app.adapters.academic import AcademicLookupError, CachedMultiAcademic

    class Empty:
        def find(self, c):
            return None

    class Down:
        def find(self, c):
            raise AcademicLookupError("429")

    class Cache(dict):
        def setex(self, key, ttl, value):
            self[key] = value

    c = cite()
    cache = Cache()
    assert CachedMultiAcademic([Empty(), Down()], cache=cache).find(c) is None
    assert not cache  # tra chưa đủ nguồn thì không ghi đệm
    with pytest.raises(AcademicLookupError):
        CachedMultiAcademic([Down(), Empty()]).find(c)
