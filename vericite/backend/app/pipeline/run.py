"""Điều phối một lượt: bóc tách → bám văn bản → Lớp 1 (Lớp 2, 3 cắm thêm ở đây) → tổng hợp."""
from collections import Counter

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.adapters.academic import get_academic
from app.adapters.llm import PROMPT_VERSION, get_llm
from app.core.security import now
from app.db.models import (CheckItems, Checks, CheckStatusEnum, ItemTypeEnum, Users,
                           VerificationLabelEnum)
from app.pipeline import layer1
from app.services.quota import get_quota


def _stage(db, check, status, stage, percent):
    check.status, check.current_stage, check.progress_percent = status, stage, percent
    check.updated_at = now()
    db.commit()


def process(db: Session, check: Checks):
    llm, academic = get_llm(), get_academic()
    text = check.raw_text_snapshot
    _stage(db, check, CheckStatusEnum.EXTRACTING, "Tách thông tin", 25)

    # Bám văn bản: bỏ mọi mục không xuất hiện nguyên văn trong đầu vào (chống LLM bịa)
    grounded, cursor = [], 0
    for citation in llm.extract(text):
        start = text.find(citation.raw_text, cursor)
        if start >= 0:
            cursor = start + len(citation.raw_text)
            grounded.append((citation, start, cursor))
    grounded = grounded[: get_quota(db, db.get(Users, check.user_id))["max_citations"]]

    _stage(db, check, CheckStatusEnum.VERIFYING, "So khớp", 50)
    db.execute(delete(CheckItems).where(CheckItems.check_id == check.id))  # chạy lại task không nhân đôi
    labels = Counter()
    for order, (c, start, end) in enumerate(grounded, 1):
        v = layer1.verify(db, academic, c)
        labels[v.label.value] += 1
        db.add(CheckItems(
            check_id=check.id, item_order=order, item_type=ItemTypeEnum.CITATION, raw_text=c.raw_text,
            char_start=start, char_end=end, verification_layer=1, label=v.label,
            reason_code=v.reason_code, reason_text_vi=v.reason_text, source_url=v.source_url,
            known_citation_id=v.known_citation_id,
            extracted_fields={"authors": c.authors, "year": c.year, "title": c.title, "doi": c.doi},
        ))

    check.citation_count = len(grounded)
    check.summary_json = {"total": len(grounded), **{lb.value: labels[lb.value] for lb in VerificationLabelEnum}}
    check.llm_model_version, check.prompt_version = llm.model_version, PROMPT_VERSION
    check.verified_at = now()
    _stage(db, check, CheckStatusEnum.COMPLETED, "Tổng hợp", 100)
