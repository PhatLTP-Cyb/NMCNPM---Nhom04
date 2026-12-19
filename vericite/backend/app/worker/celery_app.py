from celery import Celery

from app.core.config import settings

celery = Celery("vericite", broker=settings.redis_url, include=["app.worker.tasks"])
celery.conf.update(
    task_always_eager=not settings.redis_url,
    task_default_queue="single_check",  # queue batch_check: thêm khi làm U009
    task_ignore_result=True,
)
