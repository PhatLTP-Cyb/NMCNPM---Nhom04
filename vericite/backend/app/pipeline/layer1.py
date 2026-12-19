"""Lớp 1: trích dẫn có thật không. Hoàn toàn tất định."""
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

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


def verify(db: Session, academic, c: Citation) -> Verdict:
    known = db.scalar(select(KnownCitations).where(
        KnownCitations.fingerprint_hash == fingerprint(c.title, c.authors, c.year)))
    if known and known.status == KnownCitationStatusEnum.CONFIRMED_GHOST:
        return Verdict(Label.CONFLICTED, "L1-TRUNG-KHO-MA",
                       "Trùng với bản ghi trong Kho trích dẫn ma.", known_citation_id=known.id)
    if known and known.status == KnownCitationStatusEnum.VERIFIED_REAL:
        return Verdict(Label.VERIFIED, "L1-KHOP-DS-THAT", "Khớp Danh sách trích dẫn thật đã xác nhận.",
                       known.evidence_url, known.id)

    record = academic.find(c.title)
    if record is None:
        return Verdict(Label.UNVERIFIED, "L1-KHONG-TIM-THAY", "Không tìm thấy bản ghi khớp trên CSDL học thuật.")
    wrong = []
    if c.year != record.year:
        wrong.append(f"năm (ghi {c.year}, bản gốc {record.year})")
    if first_author_last(c.authors) != first_author_last(record.authors):
        wrong.append("tác giả đầu")
    if c.venue and normalize(c.venue) != normalize(record.venue):
        wrong.append(f"nơi đăng (bản gốc: {record.venue})")
    if wrong:
        return Verdict(Label.CONFLICTED, "L1-SAI-TRUONG", "Sai " + ", ".join(wrong) + ".", record.url)
    return Verdict(Label.VERIFIED, "L1-KHOP-CSDL", "Các trường cốt lõi khớp bản ghi gốc.", record.url)
