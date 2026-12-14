import smtplib

from app.core.config import get_settings
from app.services.Emailservice.email_service import EmailService
from app.workers.celery_app import celery_app

@celery_app.task(
    name="send_email",
    autoretry_for=(smtplib.SMTPException, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries":3},
)
def send_email_task(to:str, subject:str, body:str) -> None:
    EmailService(get_settings()).send_email(to, subject, body)