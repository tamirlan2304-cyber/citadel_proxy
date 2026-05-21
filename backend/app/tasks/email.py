import smtplib

from app.services.email import send_activation_key_email
from app.tasks.celery_app import celery_app


@celery_app.task(
    name="send_activation_key_email",
    autoretry_for=(smtplib.SMTPException, TimeoutError, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_activation_key_email_task(email: str, activation_key: str) -> None:
    send_activation_key_email(email, activation_key)
