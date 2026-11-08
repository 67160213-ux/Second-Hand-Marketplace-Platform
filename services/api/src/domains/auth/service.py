import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.exceptions import (
    ConflictException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)
from services.api.src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from services.api.src.models.commerce import Cart, Wishlist
from services.api.src.models.product import Product
from services.api.src.models.user import SellerVerification, User, UserProfile, UserRole
from services.api.src.schemas.auth import (
    TokenResponse,
    UserProfileResponse,
    UserProfileUpdateRequest,
    UserRegisterRequest,
)


class AuthService:
    """Authentication, identity, verification, and PDPA lifecycle service."""

    @staticmethod
    async def register(
        db: AsyncSession, data: UserRegisterRequest
    ) -> Tuple[User, TokenResponse]:
        if not data.pdpa_consent:
            raise ValidationException("PDPA consent is required to register an account.")

        existing = await db.execute(select(User).where(User.email == data.email.lower()))
        if existing.scalar_one_or_none():
            raise ConflictException("An account with this email address already exists.")

        hashed = hash_password(data.password)
        now = datetime.now(timezone.utc)

        new_user = User(
            email=data.email.lower(),
            password_hash=hashed,
            phone=data.phone,
            status="ACTIVE",
            is_email_verified=False,
            pdpa_consent_at=now,
            last_login_at=now,
        )
        db.add(new_user)
        await db.flush()

        buyer_role = UserRole(user_id=new_user.id, role_name="BUYER")
        seller_role = UserRole(user_id=new_user.id, role_name="SELLER")
        db.add_all([buyer_role, seller_role])

        profile = UserProfile(
            user_id=new_user.id,
            display_name=data.display_name,
            province=data.province,
            district=data.district,
        )
        db.add(profile)

        wishlist = Wishlist(user_id=new_user.id)
        cart = Cart(user_id=new_user.id)
        db.add_all([wishlist, cart])

        await db.commit()
        await db.refresh(new_user)

        roles = ["BUYER", "SELLER"]
        access_token = create_access_token(subject=new_user.id, roles=roles)
        token_data = TokenResponse(
            access_token=access_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=new_user.id,
            roles=roles,
        )
        return new_user, token_data

    @staticmethod
    async def authenticate(
        db: AsyncSession, email: str, password: str
    ) -> Tuple[User, TokenResponse]:
        result = await db.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password.")

        if user.status == "SUSPENDED":
            raise UnauthorizedException("Account has been suspended. Please contact support.")
        if user.status == "DEACTIVATED":
            raise UnauthorizedException("Account is deactivated.")

        user.last_login_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(user)

        roles = [r.role_name for r in user.roles]
        access_token = create_access_token(subject=user.id, roles=roles)
        token_data = TokenResponse(
            access_token=access_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            roles=roles,
        )
        return user, token_data

    @staticmethod
    def serialize_profile(user: User) -> UserProfileResponse:
        profile = user.profile
        roles = [r.role_name for r in user.roles]
        return UserProfileResponse(
            id=user.id,
            email=user.email,
            display_name=profile.display_name if profile else user.email.split("@")[0],
            full_name=profile.full_name if profile else None,
            avatar_url=profile.avatar_url if profile else None,
            bio=profile.bio if profile else None,
            province=profile.province if profile else "Bangkok",
            district=profile.district if profile else "Pathum Wan",
            rating_average=profile.rating_average if profile else 0.0,
            rating_count=profile.rating_count if profile else 0,
            status=user.status,
            roles=roles,
            is_email_verified=user.is_email_verified,
            created_at=user.created_at,
        )

    @staticmethod
    async def update_profile(
        db: AsyncSession, user: User, data: UserProfileUpdateRequest
    ) -> UserProfileResponse:
        profile = user.profile
        if not profile:
            profile = UserProfile(user_id=user.id, display_name=user.email.split("@")[0])
            db.add(profile)

        if data.display_name is not None:
            profile.display_name = data.display_name
        if data.full_name is not None:
            profile.full_name = data.full_name
        if data.avatar_url is not None:
            profile.avatar_url = data.avatar_url
        if data.bio is not None:
            profile.bio = data.bio
        if data.province is not None:
            profile.province = data.province
        if data.district is not None:
            profile.district = data.district

        await db.commit()
        await db.refresh(user)
        return AuthService.serialize_profile(user)

    @staticmethod
    def create_email_verification_token(user_id: str) -> str:
        """Create a signed short-lived email verification token (24 hours)."""
        expire = datetime.now(timezone.utc) + timedelta(hours=24)
        payload = {"sub": user_id, "type": "email_verify", "exp": expire}
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @staticmethod
    async def verify_email_token(db: AsyncSession, token: str) -> User:
        """Validate email token and set user.is_email_verified = True."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("type") != "email_verify":
                raise ValidationException("Invalid token type for email verification.")
            user_id = payload.get("sub")
        except jwt.PyJWTError:
            raise ValidationException("Email verification token is invalid or has expired.")

        user = await db.get(User, user_id)
        if not user:
            raise NotFoundException("User", user_id)

        user.is_email_verified = True
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    def create_password_reset_token(user_id: str) -> str:
        """Create a signed password reset token (1 hour expiration)."""
        expire = datetime.now(timezone.utc) + timedelta(hours=1)
        payload = {"sub": user_id, "type": "password_reset", "exp": expire}
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @staticmethod
    async def confirm_password_reset(db: AsyncSession, token: str, new_password: str) -> User:
        """Validate reset token and update password hash."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("type") != "password_reset":
                raise ValidationException("Invalid token type for password reset.")
            user_id = payload.get("sub")
        except jwt.PyJWTError:
            raise ValidationException("Password reset token is invalid or has expired.")

        user = await db.get(User, user_id)
        if not user:
            raise NotFoundException("User", user_id)

        user.password_hash = hash_password(new_password)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def submit_seller_verification(
        db: AsyncSession,
        user: User,
        id_card_url: str,
        selfie_url: str,
    ) -> SellerVerification:
        """Submit KYC documents for moderator review."""
        res = await db.execute(
            select(SellerVerification).where(SellerVerification.user_id == user.id)
        )
        existing = res.scalar_one_or_none()

        if existing:
            existing.id_card_encrypted_url = id_card_url
            existing.selfie_encrypted_url = selfie_url
            existing.verification_status = "SUBMITTED"
            existing.rejection_reason = None
            verification = existing
        else:
            verification = SellerVerification(
                user_id=user.id,
                id_card_encrypted_url=id_card_url,
                selfie_encrypted_url=selfie_url,
                verification_status="SUBMITTED",
            )
            db.add(verification)

        await db.commit()
        await db.refresh(verification)
        return verification

    @staticmethod
    async def deactivate_account(db: AsyncSession, user: User) -> None:
        """Deactivate account and archive all active listings."""
        user.status = "DEACTIVATED"

        # Mark all active listings as ARCHIVED
        prod_res = await db.execute(
            select(Product).where(Product.seller_id == user.id, Product.status == "ACTIVE")
        )
        active_products = prod_res.scalars().all()
        for prod in active_products:
            prod.status = "ARCHIVED"

        await db.commit()

    @staticmethod
    async def delete_account_pdpa(db: AsyncSession, user: User) -> None:
        """PDPA Right to Erasure / De-identification."""
        user.status = "DEACTIVATED"
        # Pseudonymize email to allow reuse while preserving FK integrity for accounting
        anon_id = uuid.uuid4().hex[:8]
        user.email = f"deleted_{anon_id}@anonymized.invalid"
        user.phone = None
        user.password_hash = "DELETED"

        # Wipe personal profile data
        if user.profile:
            user.profile.display_name = "Deleted User"
            user.profile.full_name = None
            user.profile.avatar_url = None
            user.profile.bio = None

        # Wipe sensitive KYC records if any
        verif_res = await db.execute(
            select(SellerVerification).where(SellerVerification.user_id == user.id)
        )
        verif = verif_res.scalar_one_or_none()
        if verif:
            await db.delete(verif)

        await db.commit()
