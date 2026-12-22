"""Lớp 1: trích dẫn có thật không. Hoàn toàn tất định."""
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.adapters.academic import AcademicLookupError, title_similarity
from app.adapters.llm import Citation
from app.db.models import KnownCitations, KnownCitationStatusEnum, VerificationLabelEnum as Label
from app.pipeline.fingerprint import first_author_last, fingerprint, normalize


@dataclass
class Verdict:
    label: Label
    reason_code: str
    reason_text: str
    source_url: str | None = None
    known_citation_id: object = None


def _first_author_surname(authors: str) -> str:
    """Rút họ tác giả đầu cho cả APA ('Walters, W. H.'), IEEE ('W. H. Walters and ...') và tên đầy đủ."""
    if not authors or not authors.strip():
        return ""
    # Tách tác giả đầu theo '&', ' and ', ';'
    first = re.split(r"\s+(?:and|&)\s+|;", authors.strip(), maxsplit=1, flags=re.IGNORECASE)[0].strip()
    if "," in first:
        # APA / CrossRef format: 'Walters, W. H.' -> phần trước dấu phẩy là họ
        before_comma = normalize(first.split(",")[0])
        tokens = before_comma.split()
        # Nếu phần trước dấu phẩy chỉ gồm 1 từ (hoặc cụm họ kép không có chữ cái viết tắt đầu) → giữ nguyên
        if len(tokens) == 1:
            return tokens[0]
        # Trường hợp IEEE nhiều tác giả phân cách bởi dấu phẩy: 'A. Vaswani, N. Shazeer' -> từ cuối của tác giả đầu là họ
        return tokens[-1] if tokens else ""
    tokens = normalize(first).split()
    return tokens[-1] if tokens else ""


def _venue_matches(submitted: str | None, official: str | None) -> bool:
    if not submitted or not official:
        return True
    ns, no = normalize(submitted), normalize(official)
    if not ns or not no:
        return True
    return ns == no or ns in no or no in ns


def verify(db: Session, academic, c: Citation) -> Verdict:
    known = db.scalar(select(KnownCitations).where(
        KnownCitations.fingerprint_hash == fingerprint(c.title, c.authors, c.year)))
    if known and known.status == KnownCitationStatusEnum.CONFIRMED_GHOST:
        return Verdict(Label.CONFLICTED, "L1-TRUNG-KHO-MA",
                       "Trùng với bản ghi trong Kho trích dẫn ma.", known_citation_id=known.id)
    if known and known.status == KnownCitationStatusEnum.VERIFIED_REAL:
        return Verdict(Label.VERIFIED, "L1-KHOP-DS-THAT", "Khớp Danh sách trích dẫn thật đã xác nhận.",
                       known.evidence_url, known.id)

    try:
        record = academic.find(c)
    except AcademicLookupError:
        return Verdict(
            Label.UNVERIFIED,
            "L1-KHONG-TRA-CUU",
            "Không thể tra cứu CSDL học thuật do sự cố kết nối hoặc quá thời gian chờ.",
        )

    if record is None:
        return Verdict(Label.UNVERIFIED, "L1-KHONG-TIM-THAY", "Không tìm thấy bản ghi khớp trên CSDL học thuật.")

    # Nếu tra trúng theo DOI nhưng tiêu đề bài gốc hoàn toàn khác → DOI trỏ sai bài
    if record.matched_by == "doi" and title_similarity(c.title, record.title) < 0.5:
        return Verdict(
            Label.CONFLICTED,
            "L1-DOI-SAI-BAI",
            f"DOI trỏ sang bài báo khác: {record.title}.",
            record.url,
        )

    wrong = []
    if c.year is not None and record.year is not None and c.year != record.year:
        wrong.append(f"năm (ghi {c.year}, bản gốc {record.year})")

    sub_last = _first_author_surname(c.authors) or first_author_last(c.authors)
    off_last = _first_author_surname(record.authors) or first_author_last(record.authors)
    if sub_last and off_last and sub_last != off_last:
        wrong.append("tác giả đầu")

    if not _venue_matches(c.venue, record.venue):
        wrong.append(f"nơi đăng (bản gốc: {record.venue})")

    if wrong:
        return Verdict(Label.CONFLICTED, "L1-SAI-TRUONG", "Sai " + ", ".join(wrong) + ".", record.url)
    return Verdict(Label.VERIFIED, "L1-KHOP-CSDL", "Các trường cốt lõi khớp bản ghi gốc.", record.url)
