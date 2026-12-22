from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ValidationError
from starlette.datastructures import UploadFile as StarletteUpload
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
from app.services.files import MAX_SOURCE_FILES, FileRejected, ReadFile, read_upload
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


async def _read_form(request: Request) -> tuple[CheckIn, ReadFile | None, list[ReadFile]]:
    """multipart/form-data (U004, U005): trường như JSON, thêm `file` (tệp kiểm tra) và `sources` (nhiều tệp nguồn)."""
    form = await request.form()
    try:
        uploads = [f for f in form.getlist("sources") if isinstance(f, StarletteUpload) and f.filename]
        if len(uploads) > MAX_SOURCE_FILES:
            raise FileRejected(f"Chọn {len(uploads)} tài liệu nguồn, tối đa {MAX_SOURCE_FILES} tệp mỗi lượt.")
        main = form.get("file")
        check_file = None
        if isinstance(main, StarletteUpload) and main.filename:
            check_file = read_upload(main.filename, await main.read())
        sources = [read_upload(f.filename, await f.read()) for f in uploads]
    except FileRejected as exc:
        raise HTTPException(422, str(exc)) from exc
    text_value = str(form.get("text") or "")
    if check_file is not None:
        if not check_file.has_text_layer:  # TC12: tệp kiểm tra là PDF scan thì chặn, không trừ hạn mức
            raise HTTPException(422, f"{check_file.filename}: không đọc được lớp văn bản (PDF scan). "
                                     "Vui lòng tải tệp có lớp văn bản.")
        text_value = check_file.text.replace("\f", "\n\n")
    try:
        body = CheckIn(
            title=str(form.get("title") or (check_file.filename if check_file else "")).strip()[:150],
            text=text_value or " ", source_text=str(form.get("source_text") or "") or None,
            risk_mode=str(form.get("risk_mode") or RiskModeEnum.NORMAL.value),
            llm_consent=str(form.get("llm_consent") or "").lower() in {"true", "1", "on", "yes"},
        )
    except ValidationError as exc:
        raise RequestValidationError(exc.errors()) from exc
    return body, check_file, sources


@router.post("/checks", status_code=202)
async def create_check(request: Request, user: Users = Depends(current_user), db: Session = Depends(get_db)):
    """Nhận JSON (dán văn bản) hoặc multipart/form-data (tải tệp kiểm tra và tài liệu nguồn)."""
    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        body, check_file, sources = await _read_form(request)
    else:
        try:
            body = CheckIn.model_validate(await request.json())
        except ValidationError as exc:
            raise RequestValidationError(exc.errors()) from exc
        except ValueError as exc:
            raise HTTPException(422, "Dữ liệu gửi lên không phải JSON hợp lệ") from exc
        check_file, sources = None, []
    return await run_in_threadpool(_create, db, user, body, check_file, sources)


def _create(db: Session, user: Users, body: CheckIn, check_file: ReadFile | None, sources: list[ReadFile]):
    if not body.llm_consent:
        raise HTTPException(400, "Cần đồng ý gửi văn bản tới LLM trước khi kiểm tra")
    # Khóa dòng người dùng để hai yêu cầu song song không vượt hạn mức
    db.execute(select(Users.id).where(Users.id == user.id).with_for_update())
    quota = get_quota(db, user)
    if quota["remaining"] <= 0:
        raise HTTPException(429, "Bạn đã dùng hết lượt kiểm tra hôm nay")
    prefix = f"{check_file.filename}: " if check_file else "Văn bản có "
    words = len(body.text.split())
    if words == 0:
        raise HTTPException(422, f"{check_file.filename}: không có nội dung văn bản" if check_file
                            else "Vui lòng nhập văn bản cần kiểm tra")
    if words > quota["max_words"]:
        raise HTTPException(422, f"{prefix}{vn(words)} từ, vượt giới hạn {vn(quota['max_words'])} từ")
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
        input_type=InputTypeEnum.FILE_UPLOAD if check_file else InputTypeEnum.PASTE_TEXT,
        risk_mode=body.risk_mode, llm_consent_given=True,
        status=CheckStatusEnum.QUEUED, word_count=words, raw_text_snapshot=body.text, quota_deducted=True,
    )
    db.add(check)
    db.flush()  # lấy check.id trước khi lưu tệp

    if check_file is not None:
        layer2.save_file(db, check, user, check_file.filename, check_file.mime_type, check_file.data, True,
                         UploadedFileKindEnum.SUBMISSION)
    for src in sources:
        layer2.save_file(db, check, user, src.filename, src.mime_type, src.data, src.has_text_layer,
                         UploadedFileKindEnum.SOURCE_DOCUMENT)
    if source_text is not None:
        try:
            layer2.save_source_text(db, check, user, source_text)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    db.commit()
    run_check.delay(str(check.id))
    # U005 4a: tệp nguồn là PDF scan vẫn nhận, nhưng cảnh báo; câu trích liên quan nhận Chưa xác minh được
    warnings = [f"{s.filename}: không đọc được nội dung văn bản (PDF scan chưa được hỗ trợ); "
                "câu trích cần tệp này sẽ là Chưa xác minh được." for s in sources if not s.has_text_layer]
    return {"id": check.id, "check_code": check.check_code, "warnings": warnings}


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
    files = db.execute(select(UploadedFiles.original_filename, UploadedFiles.file_kind, UploadedFiles.has_text_layer)
                       .where(UploadedFiles.check_id == check.id, UploadedFiles.deleted_at.is_(None))
                       .order_by(UploadedFiles.created_at)).all()
    sources = [f.original_filename for f in files if f.file_kind == UploadedFileKindEnum.SOURCE_DOCUMENT]
    unreadable = [f.original_filename for f in files
                  if f.file_kind == UploadedFileKindEnum.SOURCE_DOCUMENT and not f.has_text_layer]
    submission = next((f.original_filename for f in files if f.file_kind == UploadedFileKindEnum.SUBMISSION), None)
    return {
        "id": check.id, "check_code": check.check_code, "title": check.title,
        "status": check.status.value, "risk_mode": check.risk_mode.value,
        "summary": check.summary_json, "text": check.raw_text_snapshot,
        "llm_model_version": check.llm_model_version, "prompt_version": check.prompt_version,
        "verified_at": check.verified_at, "source_files": sources, "unreadable_source_files": unreadable,
        "submission_file": submission,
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
