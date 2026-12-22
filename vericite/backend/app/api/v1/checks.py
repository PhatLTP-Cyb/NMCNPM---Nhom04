from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.api.stub import stub
from app.core.deps import current_user, owned_check
from app.db.models import (
    CheckItems, Checks, CheckStatusEnum, InputTypeEnum, ReasonCodes, RiskModeEnum, UploadedFileKindEnum,
    UploadedFiles, Users,
)
from app.db.session import get_db
from app.pipeline import layer2
from app.pipeline.count import count_citations
from app.services.quota import VN, get_quota
from app.worker.tasks import run_check

router = APIRouter(tags=["checks"])


def vn(number: int) -> str:
    """10001 -> '10.001' (cách viết số của tiếng Việt)."""
    return f"{number:,}".replace(",", ".")


class CheckIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    text: str = Field(min_length=1, max_length=100_000)
    source_text: str | None = Field(default=None, max_length=100_000)
    risk_mode: RiskModeEnum = RiskModeEnum.NORMAL
    llm_consent: bool


# ponytail: khung nhận JSON dán văn bản (+ source_text cho Lớp 2). Đọc tệp PDF/DOCX multipart ở ưu tiên 2 (U004, U005).
@router.post("/checks", status_code=202)
def create_check(body: CheckIn, user: Users = Depends(current_user), db: Session = Depends(get_db)):
    if not body.llm_consent:
        raise HTTPException(400, "Cần đồng ý gửi văn bản tới LLM trước khi kiểm tra")
    # Khóa dòng người dùng để hai yêu cầu song song không vượt hạn mức
    db.execute(select(Users.id).where(Users.id == user.id).with_for_update())
    quota = get_quota(db, user)
    if quota["remaining"] <= 0:
        raise HTTPException(429, "Bạn đã dùng hết lượt kiểm tra hôm nay")
    words = len(body.text.split())
    if words == 0:
        raise HTTPException(422, "Vui lòng nhập văn bản cần kiểm tra")
    if words > quota["max_words"]:
        raise HTTPException(422, f"Văn bản có {vn(words)} từ, vượt giới hạn {vn(quota['max_words'])} từ")
    # Đếm tất định trước khi gọi LLM: vượt giới hạn thì không tạo lượt, không trừ hạn mức (TC10D)
    citations = count_citations(body.text)
    if citations > quota["max_citations"]:
        raise HTTPException(
            422, f"Phát hiện {citations} trích dẫn, vượt giới hạn {quota['max_citations']} trích dẫn mỗi lượt")

    source_text = body.source_text if body.source_text and body.source_text.strip() else None
    if source_text is not None:
        source_words = len(source_text.split())
        if source_words > quota["max_words"]:
            raise HTTPException(
                422, f"Tài liệu nguồn có {vn(source_words)} từ, vượt giới hạn {vn(quota['max_words'])} từ")

    number = db.scalar(text("SELECT nextval('check_code_seq')"))
    year = datetime.now(VN).year
    check = Checks(
        check_code=f"VC-{year}-{number:05d}", user_id=user.id, title=body.title,
        input_type=InputTypeEnum.PASTE_TEXT, risk_mode=body.risk_mode, llm_consent_given=True,
        status=CheckStatusEnum.QUEUED, word_count=words, raw_text_snapshot=body.text, quota_deducted=True,
    )
    db.add(check)
    db.flush()  # lấy check.id trước khi lưu tệp tài liệu nguồn

    if source_text is not None:
        try:
            layer2.save_source_text(db, check, user, source_text)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    db.commit()
    run_check.delay(str(check.id))
    return {"id": check.id, "check_code": check.check_code}


@router.get("/checks/{check_id}/status")
def check_status(check: Checks = Depends(owned_check)):
    return {"status": check.status.value, "stage": check.current_stage,
            "percent": check.progress_percent, "error": check.error_message}


@router.get("/checks/{check_id}")
def report(check: Checks = Depends(owned_check), db: Session = Depends(get_db)):
    rows = db.execute(
        select(CheckItems, ReasonCodes.title_vi, ReasonCodes.severity_rank)
        .join(ReasonCodes, ReasonCodes.code == CheckItems.reason_code)
        .where(CheckItems.check_id == check.id)
        .order_by(CheckItems.item_order)
    ).all()
    sources = db.scalars(select(UploadedFiles.original_filename).where(
        UploadedFiles.check_id == check.id, UploadedFiles.file_kind == UploadedFileKindEnum.SOURCE_DOCUMENT,
        UploadedFiles.deleted_at.is_(None))).all()
    return {
        "id": check.id, "check_code": check.check_code, "title": check.title,
        "status": check.status.value, "risk_mode": check.risk_mode.value,
        "summary": check.summary_json, "text": check.raw_text_snapshot,
        "llm_model_version": check.llm_model_version, "prompt_version": check.prompt_version,
        "verified_at": check.verified_at, "source_files": sources,
        "files_purged": check.files_purged_at is not None,
        "items": [{
            "id": i.id, "order": i.item_order, "severity_rank": severity, "item_type": i.item_type.value,
            "verification_layer": i.verification_layer, "raw_text": i.raw_text,
            "char_start": i.char_start, "char_end": i.char_end, "label": i.label.value,
            "reason_code": i.reason_code, "reason_title": title, "reason_text": i.reason_text_vi,
            "source_url": i.source_url,
            "similarity_score": float(i.similarity_score) if i.similarity_score is not None else None,
            "verification_detail": i.verification_detail,
        } for i, title, severity in rows],
    }


stub(router, "GET", "/checks/{check_id}/pdf", "U007", owned_check)
stub(router, "GET", "/reports/{check_code}/verify", "U007")
stub(router, "POST", "/check-items/{item_id}/feedbacks", "U010", current_user)
