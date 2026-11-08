from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.database import get_db
from services.api.src.core.security import create_refresh_token
from services.api.src.domains.auth.dependencies import get_current_user
from services.api.src.domains.auth.service import AuthService
from services.api.src.models.user import User
from services.api.src.schemas.auth import (
    TokenResponse,
    UserProfileResponse,
    UserProfileUpdateRequest,
    UserLoginRequest,
    UserRegisterRequest,
)
from services.api.src.schemas.common import ResponseEnvelope

router = APIRouter(prefix="/auth", tags=["Authentication & Identity"])


@router.post(
    "/register",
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

    # Issue HTTP-only secure refresh cookie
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
    "/login",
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

    # Issue HTTP-only refresh cookie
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
    "/logout",
    response_model=ResponseEnvelope[dict],
    status_code=status.HTTP_200_OK,
    summary="Invalidate user session",
)
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return ResponseEnvelope(success=True, data={"message": "Logged out successfully"})


@router.get(
    "/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    summary="Get current authenticated user profile",
)
async def get_me(current_user: User = Depends(get_current_user)):
    profile = AuthService.serialize_profile(current_user)
    return ResponseEnvelope(success=True, data=profile)


@router.put(
    "/me",
    response_model=ResponseEnvelope[UserProfileResponse],
    summary="Update current authenticated user profile",
)
async def update_me(
    data: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    updated = await AuthService.update_profile(db, current_user, data)
    return ResponseEnvelope(success=True, data=updated)

