"""LLM chỉ BÓC TÁCH trích dẫn, không bao giờ phán đoán đúng/sai."""
import re
from dataclasses import dataclass

PROMPT_VERSION = "extract-v0"


@dataclass
class Citation:
    raw_text: str
    authors: str
    year: int | None
    title: str
    venue: str | None
    doi: str | None


class FakeLLM:
    """Bản giả: mỗi dòng kiểu APA 'Tác giả (năm). Tiêu đề. Nơi đăng.' là một trích dẫn."""

    model_version = "fake-llm"
    _apa = re.compile(r"^(?P<authors>.+?)\s*\((?P<year>\d{4})\)\.\s*(?P<title>[^.]+)\.\s*(?P<venue>[^.,]+)?")
    _doi = re.compile(r"10\.\d{4,9}/[^\s]+")

    def extract(self, text: str) -> list[Citation]:
        found = []
        for line in text.splitlines():
            line = line.strip()
            match = self._apa.match(line)
            if match:
                doi = self._doi.search(line)
                found.append(Citation(
                    raw_text=line, authors=match["authors"], year=int(match["year"]),
                    title=match["title"].strip(), venue=(match["venue"] or "").strip() or None,
                    doi=doi.group().rstrip(".") if doi else None,
                ))
        return found


def get_llm():
    return FakeLLM()  # thêm bản thật ở đây
