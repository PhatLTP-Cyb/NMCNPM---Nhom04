import re
import unicodedata

from app.core.security import sha256


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold()
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def first_author_last(authors: str) -> str:
    return normalize(authors.split(",")[0])


def fingerprint(title: str, authors: str, year: int | None) -> str:
    return sha256(f"{normalize(title)}|{first_author_last(authors)}|{year or ''}")
