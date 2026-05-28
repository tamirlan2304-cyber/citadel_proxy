import pytest
from pydantic import ValidationError

from app.schemas.auth import UserRegister


def test_user_register_normalizes_email_and_validates_password_confirmation() -> None:
    user = UserRegister(
        email="  USER@EXAMPLE.COM  ",
        password="StrongPassword123",
        password_confirm="StrongPassword123",
    )

    assert user.email == "user@example.com"

    with pytest.raises(ValidationError):
        UserRegister(
            email="user@example.com",
            password="StrongPassword123",
            password_confirm="DifferentPassword123",
        )
