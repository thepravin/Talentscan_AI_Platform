import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import Settings

logger = logging.getLogger(__name__)

_SMTP_TIMEOUT_SECONDS = 10

class EmailService():

    def __init__(self, settings:Settings)->None:
        self._settings = settings

    def send_email(self, to:str, subject:str, body:str):
        settings = self._settings

        message = EmailMessage()
        message["From"] = str(settings.smtp_from_email)
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(
            settings.smtp_host,
            settings.smtp_port,
            timeout=_SMTP_TIMEOUT_SECONDS,
        ) as server:
            if settings.smtp_use_tls:
                server.starttls(context=ssl.create_default_context())

            password = (
                settings.smtp_password.get_secret_value()
                if settings.smtp_password
                else ""
            )

            if settings.smtp_username and password:
                server.login(settings.smtp_username, password=password)

            server.send_message(message)

        
        logger.info("Email sent to user :  %s", to)
        