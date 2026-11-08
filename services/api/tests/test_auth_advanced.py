import io
import pytest
from httpx import AsyncClient
from services.api.src.domains.auth.service import AuthService


@pytest.mark.asyncio
async def test_email_verification_flow(client: AsyncClient):
    # 1. Register test user
    reg = {
        "email": "verify.test@example.com",
        "password": "Password123!",
        "display_name": "Verify User",
        "pdpa_consent": True,
    }
    res = await client.post("/api/v1/auth/register", json=reg)
    assert res.status_code == 201
    user_id = res.json()["data"]["user_id"]

    # 2. Generate email token
    token = AuthService.create_email_verification_token(user_id)

    # 3. Verify email with token
    verify_res = await client.post("/api/v1/auth/verify-email", json={"token": token})
    assert verify_res.status_code == 200
    assert verify_res.json()["data"]["user_id"] == user_id


@pytest.mark.asyncio
async def test_password_reset_flow(client: AsyncClient):
    reg = {
        "email": "reset.test@example.com",
        "password": "OldPassword123!",
        "display_name": "Reset User",
        "pdpa_consent": True,
    }
    await client.post("/api/v1/auth/register", json=reg)

    # 1. Request reset token
    req_res = await client.post(
        "/api/v1/auth/password-reset/request", json={"email": "reset.test@example.com"}
    )
    assert req_res.status_code == 200
    token = req_res.json()["data"]["reset_token"]
    assert token is not None

    # 2. Confirm password reset with token
    confirm_res = await client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": token, "new_password": "NewBrandPassword456!"},
    )
    assert confirm_res.status_code == 200

    # 3. Verify login works with new password and fails with old
    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "reset.test@example.com", "password": "OldPassword123!"},
    )
    assert bad_login.status_code == 401

    good_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "reset.test@example.com", "password": "NewBrandPassword456!"},
    )
    assert good_login.status_code == 200


@pytest.mark.asyncio
async def test_avatar_upload_and_seller_kyc(client: AsyncClient):
    reg = {
        "email": "kyc.user@example.com",
        "password": "Password123!",
        "display_name": "KYC Candidate",
        "pdpa_consent": True,
    }
    reg_res = await client.post("/api/v1/auth/register", json=reg)
    token = reg_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Avatar upload
    img_content = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4"
    files = {"file": ("avatar.png", io.BytesIO(img_content), "image/png")}
    avatar_res = await client.post("/api/v1/users/me/avatar", files=files, headers=headers)
    assert avatar_res.status_code == 200
    assert "avatar_url" in avatar_res.json()["data"]

    # 2. Submit KYC verification
    kyc_files = {
        "id_card": ("id.jpg", io.BytesIO(img_content), "image/jpeg"),
        "selfie": ("selfie.jpg", io.BytesIO(img_content), "image/jpeg"),
    }
    kyc_res = await client.post(
        "/api/v1/users/me/verification", files=kyc_files, headers=headers
    )
    assert kyc_res.status_code == 202
    assert kyc_res.json()["data"]["verification_status"] == "SUBMITTED"


@pytest.mark.asyncio
async def test_account_deactivation_and_pdpa(client: AsyncClient):
    reg = {
        "email": "deactivate.me@example.com",
        "password": "Password123!",
        "display_name": "Deactivate Me",
        "pdpa_consent": True,
    }
    reg_res = await client.post("/api/v1/auth/register", json=reg)
    token = reg_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Deactivate
    deact_res = await client.post("/api/v1/users/me/deactivate", headers=headers)
    assert deact_res.status_code == 200

    # 2. Login should now fail with 401
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "deactivate.me@example.com", "password": "Password123!"},
    )
    assert login_res.status_code == 401

