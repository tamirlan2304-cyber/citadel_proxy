from celery import Celery

from app.core.config import settings


celery_app = Celery(
    "proxy_server",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

from app.tasks import email  # noqa: E402,F401
