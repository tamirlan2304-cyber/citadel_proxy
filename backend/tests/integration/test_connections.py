from fastapi.testclient import TestClient


def test_activate_key_assigns_virtual_machine_and_disconnect_frees_it(
    client: TestClient,
    create_virtual_machine,
    get_user_by_email,
    get_virtual_machine_by_id,
) -> None:
    virtual_machine = create_virtual_machine()

    client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123",
            "password_confirm": "StrongPassword123",
        },
    )
    user = get_user_by_email("user@example.com")

    activate_response = client.post(
        "/api/connections/activate-key",
        json={"activation_key": user.activation_key},
    )

    assert activate_response.status_code == 200

    activate_data = activate_response.json()

    assert activate_data["status"] == "connected"
    assert activate_data["user_id"] == user.id
    assert activate_data["virtual_machine"]["id"] == virtual_machine.id
    assert activate_data["access_token"]

    user_after_activation = get_user_by_email("user@example.com")
    virtual_machine_after_activation = get_virtual_machine_by_id(virtual_machine.id)

    assert user_after_activation.activation_key is None
    assert virtual_machine_after_activation.current_user_id == user.id

    disconnect_response = client.post(
        "/api/connections/disconnect",
        headers={"Authorization": f"Bearer {activate_data['access_token']}"},
    )

    virtual_machine_after_disconnect = get_virtual_machine_by_id(virtual_machine.id)

    assert disconnect_response.status_code == 204
    assert virtual_machine_after_disconnect.current_user_id is None


def test_activate_key_returns_503_when_no_virtual_machines_are_free(
    client: TestClient,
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
    user = get_user_by_email("user@example.com")

    response = client.post(
        "/api/connections/activate-key",
        json={"activation_key": user.activation_key},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "All proxies are busy"
