import logging
import uuid

from app.db.models import Checks, CheckStatusEnum
from app.db.session import SessionLocal
from app.pipeline.run import process
from app.worker.celery_app import celery

log = logging.getLogger(__name__)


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
