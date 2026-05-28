import pytest
from fastapi import HTTPException

from app.services.security import (
    create_access_token,
    decode_access_token,
    generate_activation_key,
    get_token_subject,
    hash_password,
    verify_password,
)


def test_hash_password_can_be_verified() -> None:
    password = "StrongPassword123"

    password_hash = hash_password(password)

    assert password_hash != password
    assert password_hash.startswith("pbkdf2_sha256$")
    assert verify_password(password, password_hash) is True
    assert verify_password("WrongPassword123", password_hash) is False


def test_verify_password_returns_false_for_invalid_hash() -> None:
    assert verify_password("StrongPassword123", "not-a-valid-password-hash") is False


def test_generate_activation_key_returns_unique_values() -> None:
    first_key = generate_activation_key()
    second_key = generate_activation_key()

    assert first_key != second_key
    assert len(first_key) >= 32
    assert len(second_key) >= 32


def test_access_token_round_trip_and_invalid_token() -> None:
    token = create_access_token("42")

    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert get_token_subject(token) == "42"

    with pytest.raises(HTTPException) as exc_info:
        decode_access_token("not-a-valid-token")

    assert exc_info.value.status_code == 401
