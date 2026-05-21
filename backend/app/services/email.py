import smtplib
from email.message import EmailMessage

from app.core.config import settings


def send_activation_key_email(email: str, activation_key: str) -> None:
    message = EmailMessage()
    message["Subject"] = "Your Proxy Server activation key"
    message["From"] = settings.smtp_from_email
    message["To"] = email
    message.set_content(
        "\n".join(
            [
                "Hello!",
                "",
                "Your activation key for Proxy Server:",
                activation_key,
                "",
                "Paste this key into the desktop app to connect to a proxy server.",
            ]
        )
    )

    if not settings.smtp_host:
        _print_email_to_console(email, activation_key)
        return

    if settings.smtp_use_ssl:
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as smtp:
            _send_message(smtp, message)
        return

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
        if settings.smtp_use_tls:
            smtp.starttls()

        _send_message(smtp, message)


def _send_message(smtp: smtplib.SMTP, message: EmailMessage) -> None:
    if settings.smtp_username and settings.smtp_password:
        smtp.login(settings.smtp_username, settings.smtp_password)

    smtp.send_message(message)


def _print_email_to_console(email: str, activation_key: str) -> None:
    print("=" * 60)
    print(f"Activation key for {email}")
    print(activation_key)
    print("=" * 60)
