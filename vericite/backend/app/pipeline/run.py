"""Điều phối một lượt: bóc tách → bám văn bản → Lớp 1 → Lớp 2 (Lớp 3 cắm thêm ở đây) → tổng hợp."""
from collections import Counter

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.adapters.academic import get_academic
from app.adapters.llm import PROMPT_VERSION, get_llm
from app.core.security import now
from app.db.models import (
    CheckItems,
    Checks,
    CheckStatusEnum,
    ItemTypeEnum,
    Users,
    VerificationLabelEnum,
)
from app.pipeline import layer1, layer2
from app.services.quota import get_quota


def _stage(db, check, status, stage, percent):
    check.status, check.current_stage, check.progress_percent = status, stage, percent
    check.updated_at = now()
    db.commit()


def process(db: Session, check: Checks):
    llm, academic = get_llm(), get_academic()
    text = check.raw_text_snapshot or ""
    _stage(db, check, CheckStatusEnum.EXTRACTING, "Tách thông tin", 25)

    # Bám văn bản: bỏ mọi mục không xuất hiện nguyên văn trong đầu vào (chống LLM bịa)
    grounded, cursor = [], 0
    for citation in llm.extract(text):
        start = text.find(citation.raw_text, cursor)
        if start >= 0:
            cursor = start + len(citation.raw_text)
            grounded.append((citation, start, cursor))
    grounded = grounded[: get_quota(db, db.get(Users, check.user_id))["max_citations"]]

    # Bóc câu trích trong ngoặc kép (tránh trùng vị trí với các trích dẫn Lớp 1)
    citation_ranges = [(start, end) for _, start, end in grounded]
    quotes = layer2.extract_quotes(text, exclude_ranges=citation_ranges)

    _stage(db, check, CheckStatusEnum.VERIFYING, "Tra cứu CSDL học thuật", 50)
    db.execute(delete(CheckItems).where(CheckItems.check_id == check.id))  # chạy lại task không nhân đôi

    pending_items: list[tuple[int, CheckItems]] = []
    labels = Counter()

    for c, start, end in grounded:
        v = layer1.verify(db, academic, c)
        labels[v.label.value] += 1
        pending_items.append((
            start,
            CheckItems(
                check_id=check.id,
                item_order=1,
                item_type=ItemTypeEnum.CITATION,
                raw_text=c.raw_text,
                char_start=start,
                char_end=end,
                verification_layer=1,
                label=v.label,
                reason_code=v.reason_code,
                reason_text_vi=v.reason_text,
                source_url=v.source_url,
                known_citation_id=v.known_citation_id,
                extracted_fields={"authors": c.authors, "year": c.year, "title": c.title, "doi": c.doi},
            ),
        ))

    if quotes:
        _stage(db, check, CheckStatusEnum.VERIFYING, "So khớp tài liệu nguồn", 75)
        sources = layer2.load_source_documents(db, check)
        for q in quotes:
            v2 = layer2.verify_quote(q, sources, check.risk_mode)
            labels[v2.label.value] += 1
            pending_items.append((
                q.char_start,
                CheckItems(
                    check_id=check.id,
                    item_order=1,
                    item_type=ItemTypeEnum.QUOTE,
                    raw_text=q.raw_text,
                    char_start=q.char_start,
                    char_end=q.char_end,
                    verification_layer=2,
                    label=v2.label,
                    reason_code=v2.reason_code,
                    reason_text_vi=v2.reason_text,
                    similarity_score=v2.similarity_score,
                    extracted_fields={"quote_text": q.quote_text},
                    verification_detail=v2.verification_detail,
                ),
            ))

    # Sắp xếp toàn bộ mục theo thứ tự xuất hiện trong văn bản gốc
    pending_items.sort(key=lambda pair: pair[0])
    for order, (_, item) in enumerate(pending_items, 1):
        item.item_order = order
        db.add(item)

    check.citation_count = len(grounded)
    check.summary_json = {
        "total": len(pending_items),
        **{lb.value: labels[lb.value] for lb in VerificationLabelEnum},
    }
    check.llm_model_version, check.prompt_version = llm.model_version, PROMPT_VERSION
    check.verified_at = now()
    _stage(db, check, CheckStatusEnum.COMPLETED, "Tổng hợp", 100)
