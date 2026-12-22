from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery = Celery("vericite", broker=settings.redis_url, include=["app.worker.tasks"])
celery.conf.update(
    task_always_eager=not settings.redis_url,
    task_default_queue="single_check",  # queue batch_check: thêm khi làm U009
    task_ignore_result=True,
    timezone="Asia/Ho_Chi_Minh",
    # QĐ8, GĐ-03: 02:30 hằng ngày xóa tệp và văn bản gốc quá 30 ngày, giữ báo cáo (TC26)
    beat_schedule={"purge-expired-files": {"task": "app.worker.tasks.purge_expired_files",
                                           "schedule": crontab(hour=2, minute=30)}},
)
