"""Đếm trích dẫn tất định, không gọi LLM: chặn đầu vào vượt QĐ1/QĐ2 trước khi tốn lượt (TC09, TC10D).

Cùng quy tắc với estimateCitations() ở frontend/src/pages/NewCheck.tsx: mỗi dòng không trống bắt đầu bằng
[n] hoặc "n." / "n)", hoặc có (năm), hoặc có DOI thì tính là một trích dẫn.
"""
import re

_NUMBERED = re.compile(r"^(?:\[\d+\]|\d+[.)]\s+\S)")
_YEAR = re.compile(r"\((?:19|20)\d{2}[a-z]?\)", re.IGNORECASE)
_DOI = re.compile(r"\b10\.\d{4,9}/\S+", re.IGNORECASE)


def count_citations(text: str) -> int:
    return sum(
        1 for line in (raw.strip() for raw in text.splitlines())
        if line and (_NUMBERED.match(line) or _YEAR.search(line) or _DOI.search(line))
    )
