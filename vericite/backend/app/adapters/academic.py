"""CSDL học thuật. Bản giả giữ vài bản ghi cố định; bản thật (CrossRef, Semantic Scholar, OpenAlex) cùng chữ ký."""
from dataclasses import dataclass


@dataclass
class Record:
    authors: str
    year: int
    title: str
    venue: str
    url: str


class FakeAcademic:
    records = [
        Record("Vaswani, A., Shazeer, N.", 2017, "Attention is all you need",
               "Advances in Neural Information Processing Systems", "https://arxiv.org/abs/1706.03762"),
        Record("Devlin, J., Chang, M.", 2019,
               "BERT: Pre-training of deep bidirectional transformers for language understanding",
               "Proceedings of NAACL-HLT", "https://aclanthology.org/N19-1423/"),
    ]

    def find(self, title: str) -> Record | None:
        wanted = title.casefold()
        return next((r for r in self.records if r.title.casefold() == wanted), None)


def get_academic():
    return FakeAcademic()
