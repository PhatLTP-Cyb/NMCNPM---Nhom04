"""Lớp 2: so khớp câu trích nguyên văn với tài liệu nguồn bằng RapidFuzz (QĐ6, QĐ7)."""
from __future__ import annotations

import difflib
import hashlib
import os
import re
import tempfile
import uuid
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from rapidfuzz import fuzz
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import now
from app.db.models import (
    Checks,
    RiskModeEnum,
    UploadedFileKindEnum,
    UploadedFiles,
    Users,
    VerificationLabelEnum as Label,
)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB (QĐ2)
MIN_QUOTE_CHARS = 12
MIN_QUOTE_WORDS = 3
PARTIAL_MATCH_MIN = 70.0

# Khớp câu trích nằm trong ngoặc kép thẳng "...", ngoặc cong “...” hoặc «...»
_QUOTE_RE = re.compile(
    r'(?P<open>"|“|«)(?P<body>[^"\n”»]+?)(?P<close>"|”|»)'
)


@dataclass
class Quote:
    raw_text: str
    quote_text: str
    char_start: int
    char_end: int


@dataclass
class SourceDocument:
    file_id: uuid.UUID
    filename: str
    text: str
    readable: bool = True


@dataclass
class Layer2Verdict:
    label: Label
    reason_code: str
    reason_text: str
    similarity_score: Decimal | None = None
    verification_detail: dict = field(default_factory=dict)


def get_upload_dir() -> Path:
    configured = os.environ.get("UPLOAD_DIR")
    if configured:
        return Path(configured)
    return Path(tempfile.gettempdir()) / "vericite-uploads"


def save_source_text(
    db: Session,
    check: Checks,
    user: Users,
    source_text: str,
    filename: str = "tai_lieu_nguon.txt",
) -> UploadedFiles:
    """Lưu tài liệu nguồn dạng dán thành tệp .txt ngoài webroot và ghi bảng uploaded_files (GĐ-03, QĐ8)."""
    encoded = source_text.encode("utf-8")
    if not 0 < len(encoded) <= MAX_UPLOAD_BYTES:
        raise ValueError("Tài liệu nguồn vượt giới hạn dung lượng 10 MB")
    return save_file(db, check, user, filename, "text/plain", encoded, True, UploadedFileKindEnum.SOURCE_DOCUMENT)


def save_file(
    db: Session,
    check: Checks,
    user: Users,
    filename: str,
    mime_type: str,
    data: bytes,
    has_text_layer: bool,
    kind: UploadedFileKindEnum,
) -> UploadedFiles:
    """Lưu tệp gốc ngoài webroot, tên ngẫu nhiên, và ghi bảng uploaded_files; hết hạn sau 30 ngày (GĐ-03, QĐ8)."""
    created_at = now()
    target_dir = get_upload_dir() / f"{created_at.year:04d}" / f"{created_at.month:02d}" / str(check.id)
    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(filename).suffix.lower() or ".txt"
    storage_path = target_dir / f"{uuid.uuid4().hex}{suffix}"
    storage_path.write_bytes(data)

    record = UploadedFiles(
        check_id=check.id,
        user_id=user.id,
        file_kind=kind,
        original_filename=filename[:255],
        storage_path=str(storage_path),
        mime_type=mime_type,
        file_size_bytes=len(data),
        sha256_checksum=hashlib.sha256(data).hexdigest(),
        has_text_layer=has_text_layer,
        expires_at=created_at + timedelta(days=30),
    )
    db.add(record)
    return record


def load_source_documents(db: Session, check: Checks) -> list[SourceDocument]:
    """Đọc các tệp tài liệu nguồn gắn với lượt kiểm tra (chưa bị xóa)."""
    rows = db.scalars(
        select(UploadedFiles)
        .where(
            UploadedFiles.check_id == check.id,
            UploadedFiles.file_kind == UploadedFileKindEnum.SOURCE_DOCUMENT,
            UploadedFiles.deleted_at.is_(None),
        )
        .order_by(UploadedFiles.created_at)
    ).all()

    docs: list[SourceDocument] = []
    for row in rows:
        if not row.has_text_layer:
            docs.append(SourceDocument(row.id, row.original_filename, "", readable=False))
            continue
        path = Path(row.storage_path)
        if not path.is_file():
            docs.append(SourceDocument(row.id, row.original_filename, "", readable=False))
            continue
        if row.mime_type == "text/plain":
            content = path.read_text(encoding="utf-8", errors="replace")
        else:  # PDF, DOCX: đọc lại từ tệp gốc, giữ ranh giới trang
            from app.services.files import read_upload

            try:
                content = read_upload(row.original_filename, path.read_bytes()).text
            except ValueError:
                content = ""
        docs.append(
            SourceDocument(row.id, row.original_filename, content, readable=bool(content.strip()))
        )
    return docs


def extract_quotes(
    text: str,
    exclude_ranges: list[tuple[int, int]] | None = None,
) -> list[Quote]:
    """Bóc tách các câu trích nằm trong ngoặc kép, bám nguyên văn vị trí [char_start, char_end]."""
    excluded = exclude_ranges or []
    quotes: list[Quote] = []
    for match in _QUOTE_RE.finditer(text):
        open_q, close_q = match.group("open"), match.group("close")
        # Chỉ khớp cặp ngoặc tương ứng ("...", “...”, «...»)
        if (open_q == '"' and close_q != '"') or (open_q == "“" and close_q != "”") or (open_q == "«" and close_q != "»"):
            continue
        body = match.group("body").strip()
        if len(body) < MIN_QUOTE_CHARS or len(body.split()) < MIN_QUOTE_WORDS:
            continue
        start, end = match.span()
        if any(not (end <= ex_s or start >= ex_e) for ex_s, ex_e in excluded):
            continue
        quotes.append(
            Quote(
                raw_text=text[start:end],
                quote_text=body,
                char_start=start,
                char_end=end,
            )
        )
    return quotes


def _normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _split_segments(source_text: str) -> list[tuple[int, int, str]]:
    """Tách tài liệu nguồn thành danh sách (page_number, paragraph_index, normalized_text)."""
    segments: list[tuple[int, int, str]] = []
    pages = source_text.split("\f")
    for page_idx, page_body in enumerate(pages, 1):
        raw_paras = re.split(r"\r?\n\s*\r?\n", page_body)
        if len(raw_paras) == 1:
            raw_paras = page_body.splitlines()
        para_num = 0
        for p in raw_paras:
            norm = _normalize_ws(p)
            if norm:
                para_num += 1
                segments.append((page_idx, para_num, norm))
    return segments


def _expand_to_word_boundaries(text: str, start: int, end: int) -> str:
    n = len(text)
    s = max(0, min(start, n))
    e = max(s, min(end, n))
    while s > 0 and not text[s - 1].isspace():
        s -= 1
    while e < n and not text[e].isspace():
        e += 1
    return text[s:e].strip(" \t\r\n\"'“”«»")


def _build_diff_tokens(submitted: str, source: str) -> list[dict]:
    """Tạo danh sách token diff ở mức từ để tô sáng từ bị sửa/thêm/xóa (QĐ6)."""
    sub_words = submitted.split()
    src_words = source.split()
    matcher = difflib.SequenceMatcher(None, sub_words, src_words)
    tokens: list[dict] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            tokens.append({"op": "equal", "text": " ".join(sub_words[i1:i2])})
        elif tag == "replace":
            tokens.append({
                "op": "replace",
                "submitted": " ".join(sub_words[i1:i2]),
                "source": " ".join(src_words[j1:j2]),
            })
        elif tag == "delete":
            tokens.append({"op": "delete", "submitted": " ".join(sub_words[i1:i2])})
        elif tag == "insert":
            tokens.append({"op": "insert", "source": " ".join(src_words[j1:j2])})
    return tokens


def threshold_for_mode(risk_mode: RiskModeEnum) -> float:
    return 95.0 if risk_mode == RiskModeEnum.STRICT_ACADEMIC else 90.0


def verify_quote(
    quote: Quote,
    sources: list[SourceDocument],
    risk_mode: RiskModeEnum = RiskModeEnum.NORMAL,
) -> Layer2Verdict:
    """So khớp một câu trích với tập tài liệu nguồn theo QĐ6, QĐ7."""
    threshold = threshold_for_mode(risk_mode)
    readable_sources = [s for s in sources if s.readable and s.text.strip()]

    if not readable_sources:
        return Layer2Verdict(
            label=Label.UNVERIFIED,
            reason_code="L2-NGUON-KHONG-DOC-DUOC",
            reason_text="Chưa có tài liệu nguồn hợp lệ (hoặc tệp nguồn không có lớp văn bản) để so khớp câu trích.",
            similarity_score=None,
            verification_detail={"threshold_applied": threshold},
        )

    norm_quote = _normalize_ws(quote.quote_text)
    norm_quote_lower = norm_quote.lower()

    # Bước 1: Kiểm tra khớp chính xác 100% trước (QĐ6)
    for doc in readable_sources:
        for page_num, para_idx, seg in _split_segments(doc.text):
            if norm_quote in seg:
                return Layer2Verdict(
                    label=Label.VERIFIED,
                    reason_code="L2-KHOP-NGUYEN-VAN",
                    reason_text=f"Khớp nguyên văn 100% với tài liệu nguồn (trang {page_num}, đoạn {para_idx}).",
                    similarity_score=Decimal("100.00"),
                    verification_detail={
                        "source_file_id": str(doc.file_id),
                        "source_filename": doc.filename,
                        "page_number": page_num,
                        "paragraph_index": para_idx,
                        "matched_excerpt": norm_quote,
                        "threshold_applied": threshold,
                        "diff_tokens": [{"op": "equal", "text": norm_quote}],
                    },
                )

    # Bước 2: So khớp gần đúng bằng RapidFuzz
    best_score = -1.0
    best_meta: dict = {}

    for doc in readable_sources:
        segments = _split_segments(doc.text)
        # Bổ sung toàn văn bản đã chuẩn hóa phòng trường hợp câu trích vắt qua 2 đoạn
        full_norm = _normalize_ws(doc.text)
        candidates = segments + [(1, 1, full_norm)] if len(segments) > 1 else segments

        for page_num, para_idx, seg in candidates:
            seg_lower = seg.lower()
            if len(seg_lower) <= len(norm_quote_lower):
                excerpt = seg
                score = float(fuzz.ratio(norm_quote_lower, seg_lower))
            else:
                alignment = fuzz.partial_ratio_alignment(norm_quote_lower, seg_lower)
                if alignment is None:
                    continue
                excerpt = _expand_to_word_boundaries(seg, alignment.dest_start, alignment.dest_end)
                if not excerpt:
                    excerpt = seg[alignment.dest_start : alignment.dest_end]
                score = float(fuzz.ratio(norm_quote_lower, excerpt.lower()))

            if score > best_score:
                best_score = score
                best_meta = {
                    "source_file_id": str(doc.file_id),
                    "source_filename": doc.filename,
                    "page_number": page_num,
                    "paragraph_index": para_idx,
                    "matched_excerpt": excerpt,
                }

    score_rounded = round(max(0.0, min(100.0, best_score)), 2)
    score_dec = Decimal(f"{score_rounded:.2f}")
    excerpt = best_meta.get("matched_excerpt", "")
    page_num = best_meta.get("page_number", 1)
    para_idx = best_meta.get("paragraph_index", 1)
    diff_tokens = _build_diff_tokens(norm_quote, excerpt) if excerpt else []

    detail = {
        **best_meta,
        "threshold_applied": threshold,
        "diff_tokens": diff_tokens,
    }

    if score_rounded >= 100.0:
        return Layer2Verdict(
            label=Label.VERIFIED,
            reason_code="L2-KHOP-NGUYEN-VAN",
            reason_text=f"Khớp nguyên văn 100% với tài liệu nguồn (trang {page_num}, đoạn {para_idx}).",
            similarity_score=Decimal("100.00"),
            verification_detail=detail,
        )

    # Số liệu bị sửa (vd. 18% -> 55%) chỉ lệch vài ký tự nên điểm vẫn cao, nhưng là sai lệch thực chất (QĐ6, TC19)
    changed_numbers = [
        t.get("submitted") or t.get("source") or ""
        for t in diff_tokens
        if t["op"] != "equal" and re.search(r"\d", (t.get("submitted") or "") + (t.get("source") or ""))
    ]
    if changed_numbers and score_rounded >= PARTIAL_MATCH_MIN:
        return Layer2Verdict(
            label=Label.CONFLICTED,
            reason_code="L2-SAI-LECH-CAU-TRICH",
            reason_text=(
                f"Câu trích sửa số liệu so với tài liệu nguồn (độ tương đồng {score_rounded:.2f}%, "
                f"trang {page_num}, đoạn {para_idx}); số liệu khác biệt đã được đánh dấu."
            ),
            similarity_score=score_dec,
            verification_detail=detail,
        )

    if score_rounded >= threshold:
        return Layer2Verdict(
            label=Label.VERIFIED,
            reason_code="L2-KHOP-GAN-DUNG",
            reason_text=(
                f"Khớp gần đúng {score_rounded:.2f}% với tài liệu nguồn "
                f"(đạt ngưỡng {threshold:.0f}%, trang {page_num}, đoạn {para_idx}); "
                "các từ khác biệt đã được đánh dấu."
            ),
            similarity_score=score_dec,
            verification_detail=detail,
        )

    if score_rounded >= PARTIAL_MATCH_MIN:
        return Layer2Verdict(
            label=Label.CONFLICTED,
            reason_code="L2-SAI-LECH-CAU-TRICH",
            reason_text=(
                f"Câu trích sai lệch so với tài liệu nguồn: độ tương đồng {score_rounded:.2f}% "
                f"thấp hơn ngưỡng {threshold:.0f}% (trang {page_num}, đoạn {para_idx})."
            ),
            similarity_score=score_dec,
            verification_detail=detail,
        )

    unreadable = [s.filename for s in sources if not (s.readable and s.text.strip())]
    if unreadable:  # TC12: câu trích có thể nằm trong tệp không đọc được, chưa đủ căn cứ kết luận
        return Layer2Verdict(
            label=Label.UNVERIFIED,
            reason_code="L2-NGUON-KHONG-DOC-DUOC",
            reason_text=(
                f"Không tìm thấy câu trích trong tài liệu nguồn đọc được (độ tương đồng cao nhất {score_rounded:.2f}%); "
                f"không đọc được lớp văn bản của {', '.join(unreadable)} nên chưa đủ căn cứ kết luận."
            ),
            similarity_score=score_dec,
            verification_detail=detail,
        )

    return Layer2Verdict(
        label=Label.CONFLICTED,
        reason_code="L2-KHONG-TIM-THAY-NGUON",
        reason_text=(
            f"Không tìm thấy câu trích trong tài liệu nguồn "
            f"(độ tương đồng cao nhất {score_rounded:.2f}% < 70%)."
        ),
        similarity_score=score_dec,
        verification_detail=detail,
    )
