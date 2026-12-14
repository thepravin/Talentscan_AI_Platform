from celery import Celery

from app.core.config import get_settings

settings = get_settings()

if settings.redis_url is None:
    raise RuntimeError("REDIS_URL must be set to run the Celery worker")

celery_app = Celery(
    "talentscan",
    broker=str(settings.redis_url),
    include=["app.workers.tasks"]  # tells the worker which file holds tasks
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    task_ignore_result=True,
    task_acks_late=True,
    timezone="UTC",
    broker_connection_retry_on_startup=True,
)
