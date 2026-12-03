import os
import uuid
from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import NotFoundException, ValidationException
from services.api.src.core.security import create_refresh_token
from services.api.src.domains.auth.dependencies import get_current_user, require_role
from services.api.src.domains.auth.service import AuthService
from services.api.src.models.user import SellerVerification, User, UserRole
from services.api.src.schemas.auth import (
    AdminUserRoleUpdateRequest,
    EmailVerificationRequest,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    SellerVerificationResponse,
    TokenResponse,
    UserProfileResponse,
    UserProfileUpdateRequest,
    UserLoginRequest,
    UserRegisterRequest,
)
from services.api.src.schemas.common import ResponseEnvelope

router = APIRouter(tags=["Authentication & Users"])


@router.post(
    "/auth/register",
    response_model=ResponseEnvelope[TokenResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new buyer/seller account",
)
async def register(
    data: UserRegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user, token_data = await AuthService.register(db, data)

    refresh_token = create_refresh_token(subject=user.id)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    return ResponseEnvelope(success=True, data=token_data)


@router.post(
    "/auth/login",
    response_model=ResponseEnvelope[TokenResponse],
    status_code=status.HTTP_200_OK,
    summary="Authenticate user and obtain JWT tokens",
)
async def login(
    data: UserLoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user, token_data = await AuthService.authenticate(db, data.email, data.password)

    refresh_token = create_refresh_token(subject=user.id)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    return ResponseEnvelope(success=True, data=token_data)


@router.post(
    "/auth/logout",
    response_model=ResponseEnvelope[dict],
    status_code=status.HTTP_200_OK,
    summary="Invalidate user session",
)
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return ResponseEnvelope(success=True, data={"message": "Logged out successfully"})


@router.post(
    "/auth/verify-email",
    response_model=ResponseEnvelope[dict],
    summary="Verify user email address using token",
)
async def verify_email(
    data: EmailVerificationRequest,
    db: AsyncSession = Depends(get_db),
):
    user = await AuthService.verify_email_token(db, data.token)
    return ResponseEnvelope(
        success=True,
        data={"message": "Email verified successfully.", "user_id": user.id},
    )


@router.post(
    "/auth/password-reset/request",
    response_model=ResponseEnvelope[dict],
    summary="Request a password reset link/token",
)
async def request_password_reset(
    data: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(User).where(User.email == data.email.lower()))
    user = res.scalar_one_or_none()
    token = None
    if user:
        token = AuthService.create_password_reset_token(user.id)
        if settings.SMTP_HOST and settings.SMTP_USER and token:
            try:
                import smtplib
                from email.message import EmailMessage

                msg = EmailMessage()
                msg["Subject"] = "2HandToYou — รหัสกู้คืนรหัสผ่าน (Password Reset)"
                msg["From"] = settings.SMTP_FROM
                msg["To"] = user.email
                msg.set_content(f"รหัสกู้คืนรหัสผ่านของคุณคือ:\n\n{token}\n\nนำรหัสนี้ไปกรอกในหน้า Forgot Password เพื่อตั้งรหัสผ่านใหม่ครับ")
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=5) as server:
                    server.starttls()
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                    server.send_message(msg)
            except Exception:
                pass
    return ResponseEnvelope(
        success=True,
        data={
            "message": "If this email exists, a password reset token has been dispatched.",
            "reset_token": token if settings.DEBUG else None,
        },
    )


@router.post(
    "/auth/password-reset/confirm",
    response_model=ResponseEnvelope[dict],
    summary="Confirm password reset with valid token",
)
async def confirm_password_reset(
    data: PasswordResetConfirmRequest,
    db: AsyncSession = Depends(get_db),
):
    user = await AuthService.confirm_password_reset(db, data.token, data.new_password)
    return ResponseEnvelope(
        success=True,
        data={"message": "Password has been successfully updated. You may now log in."},
    )


# -------------------------------------------------------------
# User Profile Endpoints
# -------------------------------------------------------------
@router.get(
    "/users/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    summary="Get current authenticated user profile",
)
@router.get(
    "/auth/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    include_in_schema=False,
)
async def get_me(current_user: User = Depends(get_current_user)):
    profile = AuthService.serialize_profile(current_user)
    return ResponseEnvelope(success=True, data=profile)


@router.put(
    "/users/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    summary="Update current authenticated user profile",
)
@router.put(
    "/auth/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    include_in_schema=False,
)
async def update_me(
    data: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    updated = await AuthService.update_profile(db, current_user, data)
    return ResponseEnvelope(success=True, data=updated)


@router.post(
    "/users/me/avatar",
    response_model=ResponseEnvelope[dict],
    summary="Upload profile avatar image",
)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Validate mime type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise ValidationException("Avatar must be JPEG, PNG, or WebP format.")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise ValidationException("Avatar image file size must be less than 5MB.")

    # Save to local storage uploads directory
    uploads_dir = os.path.join(os.getcwd(), "data", "uploads", "avatars")
    os.makedirs(uploads_dir, exist_ok=True)
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}.webp"
    file_path = os.path.join(uploads_dir, filename)

    with open(file_path, "wb") as f:
        f.write(content)

    avatar_url = f"/uploads/avatars/{filename}"
    if current_user.profile:
        current_user.profile.avatar_url = avatar_url
    await db.commit()

    return ResponseEnvelope(success=True, data={"avatar_url": avatar_url})


@router.post(
    "/users/me/verification",
    response_model=ResponseEnvelope[SellerVerificationResponse],
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit seller verification KYC documents",
)
async def submit_verification(
    id_card: UploadFile = File(...),
    selfie: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Store KYC documents in secure directory
    kyc_dir = os.path.join(os.getcwd(), "data", "secure_kyc")
    os.makedirs(kyc_dir, exist_ok=True)

    id_name = f"{current_user.id}_idcard_{uuid.uuid4().hex[:8]}.jpg"
    selfie_name = f"{current_user.id}_selfie_{uuid.uuid4().hex[:8]}.jpg"

    with open(os.path.join(kyc_dir, id_name), "wb") as f:
        f.write(await id_card.read())
    with open(os.path.join(kyc_dir, selfie_name), "wb") as f:
        f.write(await selfie.read())

    verification = await AuthService.submit_seller_verification(
        db,
        current_user,
        id_card_url=f"/secure/kyc/{id_name}",
        selfie_url=f"/secure/kyc/{selfie_name}",
    )

    return ResponseEnvelope(
        success=True,
        data=SellerVerificationResponse(
            id=verification.id,
            user_id=verification.user_id,
            verification_status=verification.verification_status,
            rejection_reason=verification.rejection_reason,
            created_at=verification.created_at,
        ),
    )


@router.post(
    "/users/me/deactivate",
    response_model=ResponseEnvelope[dict],
    summary="Deactivate user account and hide listings",
)
async def deactivate_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await AuthService.deactivate_account(db, current_user)
    return ResponseEnvelope(
        success=True,
        data={"message": "Your account has been deactivated and active listings archived."},
    )


@router.delete(
    "/users/me",
    response_model=ResponseEnvelope[dict],
    summary="PDPA Right to Erasure / Account hard pseudonymization",
)
async def delete_me_pdpa(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await AuthService.delete_account_pdpa(db, current_user)
    return ResponseEnvelope(
        success=True,
        data={"message": "Your account has been anonymized in accordance with PDPA guidelines."},
    )


# -------------------------------------------------------------
# Admin User Management Endpoints
# -------------------------------------------------------------
@router.get(
    "/admin/users",
    response_model=ResponseEnvelope[List[UserProfileResponse]],
    summary="List all users (Admin only)",
)
async def admin_list_users(
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(User).order_by(User.created_at.desc()))
    users = res.scalars().all()
    serialized = [AuthService.serialize_profile(u) for u in users]
    return ResponseEnvelope(success=True, data=serialized)


@router.put(
    "/admin/users/{user_id}/roles",
    response_model=ResponseEnvelope[UserProfileResponse],
    summary="Update roles for a user (Admin only)",
)
async def admin_update_roles(
    user_id: str,
    data: AdminUserRoleUpdateRequest,
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    target = await db.get(User, user_id)
    if not target:
        raise NotFoundException("User", user_id)

    # Delete existing roles
    del_res = await db.execute(select(UserRole).where(UserRole.user_id == target.id))
    for r in del_res.scalars().all():
        await db.delete(r)

    # Assign new roles
    for r_name in data.roles:
        new_role = UserRole(user_id=target.id, role_name=r_name.upper())
        db.add(new_role)

    await db.commit()
    await db.refresh(target)
    return ResponseEnvelope(success=True, data=AuthService.serialize_profile(target))


_FALLBACK_OTP_STORE: dict = {}


async def _store_phone_otp(key: str, otp_code: str, ttl_seconds: int = 300) -> None:
    import time
    import redis.asyncio as aioredis

    try:
        client = aioredis.from_url(
            settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1.5
        )
        try:
            await client.set(f"phone_otp:{key}", otp_code, ex=ttl_seconds)
            return
        finally:
            await client.aclose()
    except Exception:
        _FALLBACK_OTP_STORE[key] = {
            "otp": otp_code,
            "expires_at": time.time() + ttl_seconds,
        }


async def _verify_and_consume_phone_otp(key: str, otp_code: str) -> bool:
    import time
    import redis.asyncio as aioredis

    try:
        client = aioredis.from_url(
            settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1.5
        )
        try:
            redis_key = f"phone_otp:{key}"
            stored = await client.get(redis_key)
            if not stored or stored != otp_code:
                return False
            await client.delete(redis_key)
            return True
        finally:
            await client.aclose()
    except Exception:
        entry = _FALLBACK_OTP_STORE.get(key)
        if not entry or entry["expires_at"] < time.time() or entry["otp"] != otp_code:
            return False
        _FALLBACK_OTP_STORE.pop(key, None)
        return True


class PhoneOtpRequest(BaseModel):
    phone: str = Field(..., min_length=9, max_length=20)


class PhoneOtpVerifyRequest(BaseModel):
    phone: str = Field(..., min_length=9, max_length=20)
    otp: str = Field(..., min_length=4, max_length=8)


@router.post(
    "/auth/phone-otp/request",
    response_model=ResponseEnvelope[dict],
    summary="Request 6-digit SMS OTP for phone verification",
)
async def request_phone_otp(
    data: PhoneOtpRequest,
    current_user: User = Depends(get_current_user),
):
    import random
    import httpx

    otp_code = f"{random.randint(100000, 999999)}"
    await _store_phone_otp(f"{current_user.id}:{data.phone.strip()}", otp_code, ttl_seconds=300)

    delivery = "DEV_PREVIEW"
    if settings.SMS_WEBHOOK_URL:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                await client.post(
                    settings.SMS_WEBHOOK_URL,
                    json={"phone": data.phone.strip(), "message": f"2HandToYou OTP: {otp_code}"},
                )
            delivery = "SMS_WEBHOOK"
        except Exception:
            pass

    return ResponseEnvelope(
        success=True,
        data={
            "message": f"ส่งรหัส OTP ไปยังเบอร์ {data.phone.strip()} แล้ว",
            "delivery_mode": delivery,
            "dev_otp": otp_code if delivery == "DEV_PREVIEW" else None,
        },
    )


@router.post(
    "/auth/phone-otp/verify",
    response_model=ResponseEnvelope[dict],
    summary="Verify 6-digit SMS OTP and bind verified phone number to account",
)
async def verify_phone_otp(
    data: PhoneOtpVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    key = f"{current_user.id}:{data.phone.strip()}"
    is_valid = await _verify_and_consume_phone_otp(key, data.otp.strip())
    if not is_valid:
        raise ValidationException("รหัส OTP ไม่ถูกต้องหรือหมดอายุแล้ว")
    usr = await db.get(User, current_user.id)
    if usr:
        usr.phone = data.phone.strip()
        await db.commit()

    return ResponseEnvelope(
        success=True,
        data={"message": "ยืนยันเบอร์โทรศัพท์สำเร็จ", "phone": data.phone.strip()},
    )
