from datetime import datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.exceptions import ConflictException, UnauthorizedException, ValidationException
from services.api.src.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from services.api.src.models.commerce import Cart, Wishlist
from services.api.src.models.user import User, UserProfile, UserRole
from services.api.src.schemas.auth import (
    TokenResponse,
    UserProfileResponse,
    UserProfileUpdateRequest,
    UserRegisterRequest,
)


class AuthService:
    """Authentication and identity lifecycle management."""

    @staticmethod
    async def register(
        db: AsyncSession, data: UserRegisterRequest
    ) -> Tuple[User, TokenResponse]:
        if not data.pdpa_consent:
            raise ValidationException("PDPA consent is required to register an account.")

        # Check existing email
        existing = await db.execute(select(User).where(User.email == data.email.lower()))
        if existing.scalar_one_or_none():
            raise ConflictException("An account with this email address already exists.")

        hashed = hash_password(data.password)
        now = datetime.now(timezone.utc)

        # Create user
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

        # Assign default dual roles (BUYER and SELLER)
        buyer_role = UserRole(user_id=new_user.id, role_name="BUYER")
        seller_role = UserRole(user_id=new_user.id, role_name="SELLER")
        db.add_all([buyer_role, seller_role])

        # Create user profile
        profile = UserProfile(
            user_id=new_user.id,
            display_name=data.display_name,
            province=data.province,
            district=data.district,
        )
        db.add(profile)

        # Initialize user's wishlist and cart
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

        # Update last login timestamp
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

