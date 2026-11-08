import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_user_registration_and_login(client: AsyncClient):
    # 1. Register new user
    reg_payload = {
        "email": "somchai.dev@example.com",
        "password": "StrongPassword123!",
        "display_name": "Somchai Tech",
        "phone": "+66812345678",
        "province": "Bangkok",
        "district": "Chatuchak",
        "pdpa_consent": True,
    }
    res = await client.post("/api/v1/auth/register", json=reg_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "roles" in data["data"]
    assert "BUYER" in data["data"]["roles"]
    assert "SELLER" in data["data"]["roles"]

    # 2. Prevent duplicate email registration
    res_dup = await client.post("/api/v1/auth/register", json=reg_payload)
    assert res_dup.status_code == 409
    dup_data = res_dup.json()
    assert dup_data["success"] is False
    assert dup_data["error"]["code"] == "CONFLICT"

    # 3. Login with correct credentials
    login_payload = {
        "email": "somchai.dev@example.com",
        "password": "StrongPassword123!",
    }
    res_login = await client.post("/api/v1/auth/login", json=login_payload)
    assert res_login.status_code == 200
    token = res_login.json()["data"]["access_token"]

    # 4. Fetch authenticated user profile
    headers = {"Authorization": f"Bearer {token}"}
    res_me = await client.get("/api/v1/auth/me", headers=headers)
    assert res_me.status_code == 200
    profile = res_me.json()["data"]
    assert profile["email"] == "somchai.dev@example.com"
    assert profile["display_name"] == "Somchai Tech"
    assert profile["province"] == "Bangkok"

    # 5. Prevent login with wrong password
    bad_login = {
        "email": "somchai.dev@example.com",
        "password": "WrongPassword999!",
    }
    res_bad = await client.post("/api/v1/auth/login", json=bad_login)
    assert res_bad.status_code == 401

