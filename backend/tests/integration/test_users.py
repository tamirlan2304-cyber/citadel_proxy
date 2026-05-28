from unittest.mock import Mock

from fastapi.testclient import TestClient


def test_refresh_activation_key_changes_key_and_sends_email(
    client: TestClient,
    email_task_delay: Mock,
    get_user_by_email,
) -> None:
    client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
            "password_confirm": "StrongPassword123",
        },
    )

    user_before = get_user_by_email("user@example.com")
    old_activation_key = user_before.activation_key

    token = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
        },
    ).json()["access_token"]

    email_task_delay.reset_mock()

    response = client.post(
        "/api/users/me/activation-key",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    user_after = get_user_by_email("user@example.com")

    assert user_after.activation_key is not None
    assert user_after.activation_key != old_activation_key
    email_task_delay.assert_called_once_with("user@example.com", user_after.activation_key)


def test_change_password_updates_login_credentials(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
            "password_confirm": "StrongPassword123",
        },
    )

    token = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
        },
    ).json()["access_token"]

    change_password_response = client.post(
        "/api/users/me/change-password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "old_password": "StrongPassword123",
            "new_password": "NewStrongPassword123",
        },
    )

    old_login_response = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
        },
    )
    new_login_response = client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "NewStrongPassword123",
        },
    )

    assert change_password_response.status_code == 204
    assert old_login_response.status_code == 401
    assert new_login_response.status_code == 200
