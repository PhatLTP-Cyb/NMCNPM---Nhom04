"""Lớp 1: trích dẫn có thật không. Hoàn toàn tất định."""
import re
import unicodedata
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


def _plain(text: str) -> str:
    """Chuẩn hóa và bỏ dấu: CSDL hay ghi 'Muller' cho 'Müller', 'Nguyen' cho 'Nguyễn'."""
    text = unicodedata.normalize("NFKD", (text or "").replace("đ", "d").replace("Đ", "D"))
    return normalize("".join(ch for ch in text if not unicodedata.combining(ch)))


def _missing_coauthors(submitted: str | None, official: str | None) -> list[str]:
    """Họ trong danh sách tác giả đã ghi mà không xuất hiện ở bản gốc (vd. ghi 'Ng, Schmidhuber' thay 'Bengio, Hinton').

    So theo từ: bỏ chữ viết tắt một ký tự, 'and', 'et al'. Bản gốc không có tác giả thì không kết luận.
    """
    if not submitted or not official:
        return []
    official_tokens = set(_plain(official).split())
    if not official_tokens:
        return []
    out = []
    for tok in _plain(submitted).split():
        if len(tok) < 2 or tok in {"and", "et", "al"} or tok in official_tokens or tok in out:
            continue
        out.append(tok)
    return out


_VENUE_STOP ={"the", "of", "on", "in", "and", "for", "a", "an", "proceedings", "journal", "conference",
               "international", "annual", "meeting", "transactions", "advances", "workshop", "volume", "vol"}


def _is_subsequence(short: str, long: str) -> bool:
    it = iter(long)
    return all(ch in it for ch in short)


def _venue_matches(submitted: str | None, official: str | None) -> bool:
    """Nơi đăng khớp nếu trùng/chứa nhau, trùng phần lớn từ khóa, hoặc là tên viết tắt (NeurIPS, NAACL-HLT, EMNLP)."""
    if not submitted or not official:
        return True
    ns, no = normalize(submitted), normalize(official)
    if not ns or not no or ns == no or ns in no or no in ns:
        return True
    ts = {t for t in ns.split() if t not in _VENUE_STOP and not t.isdigit()}
    to = {t for t in no.split() if t not in _VENUE_STOP and not t.isdigit()}
    if ts and to and len(ts & to) / min(len(ts), len(to)) >= 0.6:
        return True
    # Viết tắt: chữ cái đầu các từ của tên đầy đủ chứa tên viết tắt theo thứ tự (EMNLP ⊂ e-m-n-l-p)
    initials_o = "".join(t[0] for t in no.split() if t not in {"the", "of", "on", "in", "and", "for", "a", "an"})
    initials_s = "".join(t[0] for t in ns.split() if t not in {"the", "of", "on", "in", "and", "for", "a", "an"})
    def acronyms(value: str) -> list[str]:
        words = re.findall(r"\b[A-Z][A-Za-z]*[A-Z][A-Za-z]*\b", value)
        return [{"neurips": "nips"}.get(w.lower(), w.lower()) for w in words if 3 <= len(w) <= 10]

    # NeurIPS = Neural Information Processing Systems; viết tắt bên này đối chiếu tên đầy đủ bên kia
    if any(_is_subsequence(a, initials_o) for a in acronyms(submitted)):
        return True
    if any(_is_subsequence(a, initials_s) for a in acronyms(official)):
        return True
    return False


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
    if sub_last and off_last and _plain(sub_last) != _plain(off_last):
        wrong.append("tác giả đầu")
    else:
        missing = _missing_coauthors(c.authors, record.authors)
        if missing:
            wrong.append(f"đồng tác giả ({', '.join(missing)} không có trong bản gốc)")

    if not _venue_matches(c.venue, record.venue):
        wrong.append(f"nơi đăng (bản gốc: {record.venue})")

    # Khớp theo tiêu đề mà lệch từ 2 trường trở lên thường là bài khác trùng tên hoặc bản đăng lại
    # (vd. GAN 2014 in lại trên CACM 2020): chưa đủ căn cứ để nói là sai (QĐ4, NFR-02)
    if record.matched_by == "title" and len(wrong) >= 2:
        return Verdict(Label.UNVERIFIED, "L1-KHONG-TIM-THAY",
                       "Chỉ tìm thấy bản ghi trùng tiêu đề nhưng khác " + ", ".join(wrong)
                       + " (có thể là bài khác hoặc bản đăng lại). Chưa đủ căn cứ để kết luận.", record.url)
    if wrong:
        return Verdict(Label.CONFLICTED, "L1-SAI-TRUONG", "Sai " + ", ".join(wrong) + ".", record.url)
    return Verdict(Label.VERIFIED, "L1-KHOP-CSDL", "Các trường cốt lõi khớp bản ghi gốc.", record.url)
