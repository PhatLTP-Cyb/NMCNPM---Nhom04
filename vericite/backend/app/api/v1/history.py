"""U008: lịch sử kiểm tra của chính người dùng (S09)."""
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.deps import current_user, owned_check
from app.db.models import AuditLogs, Checks, UploadedFiles, Users
from app.services.quota import VN
from app.db.session import get_db

router = APIRouter(tags=["history"])
log = logging.getLogger(__name__)


@router.get("/checks")
def list_checks(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    user: Users = Depends(current_user), db: Session = Depends(get_db),
):
    files = (select(UploadedFiles.check_id, func.count().label("n"), func.min(UploadedFiles.expires_at).label("exp"))
             .where(UploadedFiles.deleted_at.is_(None)).group_by(UploadedFiles.check_id).subquery())
    rows = db.execute(
        select(Checks, files.c.n, files.c.exp).outerjoin(files, files.c.check_id == Checks.id)
        .where(Checks.user_id == user.id).order_by(Checks.created_at.desc())
        .offset((page - 1) * page_size).limit(page_size)
    ).all()
    total = db.scalar(select(func.count()).select_from(Checks).where(Checks.user_id == user.id))
    return {
        "total": total, "page": page, "page_size": page_size,
        "items": [{
            "id": c.id, "check_code": c.check_code, "title": c.title, "created_at": c.created_at,
            "risk_mode": c.risk_mode.value, "status": c.status.value, "summary": c.summary_json,
            "file_count": n or 0, "files_expire_at": exp, "files_purged": c.files_purged_at is not None,
        } for c, n, exp in rows],
    }


@router.delete("/checks/{check_id}", status_code=204)
def delete_check(check: Checks = Depends(owned_check), db: Session = Depends(get_db)):
    """Xóa vĩnh viễn lượt, các mục và tệp (QĐ8). Mục, tệp, phiếu báo lỗi xóa theo ON DELETE CASCADE."""
    # Ghi lại ngày đã trừ lượt để xóa lượt không "hoàn" hạn mức trong ngày (services/quota.py)
    db.add(AuditLogs(
        actor_id=check.user_id, actor_role=check.user.role, action="DELETE_CHECK", target_entity="checks",
        target_id=str(check.id), reason="Người dùng xóa lượt kiểm tra",
        diff_payload={"check_code": check.check_code,
                      "quota_day": check.created_at.astimezone(VN).date().isoformat() if check.quota_deducted else None},
    ))
    paths = db.scalars(select(UploadedFiles.storage_path).where(UploadedFiles.check_id == check.id)).all()
    db.execute(delete(Checks).where(Checks.id == check.id))
    db.commit()
    for path in paths:  # xóa tệp sau khi CSDL đã xóa xong: lỗi đĩa không để lại bản ghi trỏ vào tệp mất
        try:
            Path(path).unlink(missing_ok=True)
        except OSError:
            log.warning("Không xóa được tệp %s", path)
