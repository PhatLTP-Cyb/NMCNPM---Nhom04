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
    original = Record("Goodfellow, Ian", 2014, "Generative adversarial nets",
                      "Advances in Neural Information Processing Systems", "https://example.org", matched_by="title")
    v = verify(NoDb(), OneRecord(original), cite(year=2016))
    assert (v.label.value, v.reason_code) == ("conflicted", "L1-SAI-TRUONG")
    assert "ghi 2016, bản gốc 2014" in v.reason_text
