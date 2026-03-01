from fastapi.testclient import TestClient


def test_register_login_refresh(client: TestClient) -> None:
    register_payload = {"email": "sara@example.com", "password": "supersecure", "frequency": "monthly"}
    register_response = client.post("/api/v1/auth/register", json=register_payload)
    assert register_response.status_code == 201, register_response.text
    register_data = register_response.json()
    assert register_data["access_token"]
    assert register_data["refresh_token"]
    assert register_data["user"]["email"] == "sara@example.com"

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "sara@example.com", "password": "supersecure"},
    )
    assert login_response.status_code == 200, login_response.text
    login_data = login_response.json()
    assert login_data["access_token"]
    assert login_data["refresh_token"]

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login_data["refresh_token"]},
    )
    assert refresh_response.status_code == 200, refresh_response.text
    assert refresh_response.json()["access_token"]


def test_login_fails_for_wrong_password(client: TestClient) -> None:
    client.post("/api/v1/auth/register", json={"email": "nina@example.com", "password": "supersecure"})
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nina@example.com", "password": "wrongpass123"},
    )
    assert response.status_code == 401

