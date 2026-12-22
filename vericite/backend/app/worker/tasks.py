import logging
import uuid
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select

from app.core.security import now
from app.db.models import Checks, CheckStatusEnum, UploadedFiles
from app.db.session import SessionLocal
from app.pipeline.run import process
from app.worker.celery_app import celery

log = logging.getLogger(__name__)
FILE_TTL = timedelta(days=30)


@celery.task
def run_check(check_id: str):
    with SessionLocal() as db:
        check = db.get(Checks, uuid.UUID(check_id))
        if check is None or check.status == CheckStatusEnum.COMPLETED:
            return
        try:
            process(db, check)
        except Exception:
            log.exception("Lượt %s lỗi", check_id)
            db.rollback()
            check.status, check.quota_deducted = CheckStatusEnum.FAILED, False  # hoàn hạn mức (NFR-08)
            check.error_message = "Hệ thống gặp lỗi khi xử lý. Lượt này không bị tính."
            db.commit()


@celery.task
def purge_expired_files() -> int:
    """Xóa vĩnh viễn tệp tải lên đã quá hạn 30 ngày và văn bản gốc của lượt đó; báo cáo và các mục giữ nguyên."""
    with SessionLocal() as db:
        rows = db.scalars(select(UploadedFiles).where(
            UploadedFiles.deleted_at.is_(None), UploadedFiles.expires_at <= now())).all()
        stamp = now()
        for row in rows:
            Path(row.storage_path).unlink(missing_ok=True)
            row.deleted_at = stamp
        # Văn bản gốc cũng là dữ liệu người dùng gửi lên: xóa cùng hạn, kể cả lượt chỉ dán văn bản
        checks = db.scalars(select(Checks).where(
            Checks.files_purged_at.is_(None), Checks.created_at <= stamp - FILE_TTL)).all()
        for check in checks:
            check.raw_text_snapshot = None
            check.files_purged_at = stamp
        db.commit()
        log.info("Dọn dữ liệu quá 30 ngày: %d tệp, %d lượt", len(rows), len(checks))
        return len(rows)
