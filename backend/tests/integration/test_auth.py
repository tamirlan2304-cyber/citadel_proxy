from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.models import User


def test_register_creates_user_and_sends_activation_email(
    client: TestClient,
    email_task_delay: Mock,
    get_user_by_email,
) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "email": "USER@example.com",
            "password": "StrongPassword123",
            "password_confirm": "StrongPassword123",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "message": "Registration complete. Activation key has been sent to your email.",
    }

    user = get_user_by_email("user@example.com")

    assert isinstance(user, User)
    assert user.activation_key is not None
    assert user.activation_key_expires is not None
    email_task_delay.assert_called_once_with("user@example.com", user.activation_key)


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    payload = {
        "email": "user@example.com",
        "password": "StrongPassword123",
        "password_confirm": "StrongPassword123",
    }

    first_response = client.post("/api/auth/register", json=payload)
    second_response = client.post("/api/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Email already registered"


def test_login_returns_access_token_and_allows_getting_profile(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
            "password_confirm": "StrongPassword123",
        },
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    profile_response = client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "user@example.com"
