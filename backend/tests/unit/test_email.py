from email.message import EmailMessage

import pytest

from app.services import email as email_service
from app.tasks import email as email_task_module


class FakeSMTP:
    instances = []

    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.started_tls = False
        self.login_calls = []
        self.sent_messages: list[EmailMessage] = []

        self.instances.append(self)

    def __enter__(self) -> "FakeSMTP":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        return None

    def starttls(self) -> None:
        self.started_tls = True

    def login(self, username: str, password: str) -> None:
        self.login_calls.append((username, password))

    def send_message(self, message: EmailMessage) -> None:
        self.sent_messages.append(message)


@pytest.fixture(autouse=True)
def reset_fake_smtp() -> None:
    FakeSMTP.instances = []


def test_send_activation_key_email_prints_to_console_without_smtp_host(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(email_service.settings, "smtp_host", None)

    email_service.send_activation_key_email(
        "user@example.com",
        "activation-key-123",
    )

    output = capsys.readouterr().out

    assert "Activation key for user@example.com" in output
    assert "activation-key-123" in output
    assert FakeSMTP.instances == []


def test_send_activation_key_email_uses_smtp_tls_and_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(email_service.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setattr(email_service.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(email_service.settings, "smtp_port", 587)
    monkeypatch.setattr(email_service.settings, "smtp_username", "smtp-user")
    monkeypatch.setattr(email_service.settings, "smtp_password", "smtp-password")
    monkeypatch.setattr(email_service.settings, "smtp_from_email", "from@example.com")
    monkeypatch.setattr(email_service.settings, "smtp_use_tls", True)
    monkeypatch.setattr(email_service.settings, "smtp_use_ssl", False)

    email_service.send_activation_key_email(
        "user@example.com",
        "activation-key-123",
    )

    smtp = FakeSMTP.instances[0]
    message = smtp.sent_messages[0]

    assert smtp.host == "smtp.example.com"
    assert smtp.port == 587
    assert smtp.started_tls is True
    assert smtp.login_calls == [("smtp-user", "smtp-password")]
    assert message["Subject"] == "Your Proxy Server activation key"
    assert message["From"] == "from@example.com"
    assert message["To"] == "user@example.com"
    assert "activation-key-123" in message.get_content()


def test_send_activation_key_email_uses_smtp_ssl_without_starttls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", FakeSMTP)
    monkeypatch.setattr(email_service.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(email_service.settings, "smtp_port", 465)
    monkeypatch.setattr(email_service.settings, "smtp_username", "smtp-user")
    monkeypatch.setattr(email_service.settings, "smtp_password", "smtp-password")
    monkeypatch.setattr(email_service.settings, "smtp_use_tls", True)
    monkeypatch.setattr(email_service.settings, "smtp_use_ssl", True)

    email_service.send_activation_key_email(
        "user@example.com",
        "activation-key-123",
    )

    smtp = FakeSMTP.instances[0]

    assert smtp.host == "smtp.example.com"
    assert smtp.port == 465
    assert smtp.started_tls is False
    assert smtp.login_calls == [("smtp-user", "smtp-password")]
    assert smtp.sent_messages[0]["To"] == "user@example.com"


def test_send_activation_key_email_skips_login_without_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(email_service.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setattr(email_service.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(email_service.settings, "smtp_port", 1025)
    monkeypatch.setattr(email_service.settings, "smtp_username", None)
    monkeypatch.setattr(email_service.settings, "smtp_password", None)
    monkeypatch.setattr(email_service.settings, "smtp_use_tls", False)
    monkeypatch.setattr(email_service.settings, "smtp_use_ssl", False)

    email_service.send_activation_key_email(
        "user@example.com",
        "activation-key-123",
    )

    smtp = FakeSMTP.instances[0]

    assert smtp.started_tls is False
    assert smtp.login_calls == []
    assert len(smtp.sent_messages) == 1


def test_send_activation_key_email_task_calls_email_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = []

    def fake_send_activation_key_email(email: str, activation_key: str) -> None:
        calls.append((email, activation_key))

    monkeypatch.setattr(
        email_task_module,
        "send_activation_key_email",
        fake_send_activation_key_email,
    )

    email_task_module.send_activation_key_email_task(
        "user@example.com",
        "activation-key-123",
    )

    assert calls == [("user@example.com", "activation-key-123")]
