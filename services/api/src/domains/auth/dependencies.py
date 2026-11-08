from typing import List, Optional
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import ForbiddenException, UnauthorizedException
from services.api.src.core.security import decode_token
from services.api.src.models.user import User

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Dependency that extracts, verifies, and loads the authenticated user."""
    if not credentials or not credentials.credentials:
        raise UnauthorizedException("Authentication token required")

    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise UnauthorizedException("Invalid or expired authentication token")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token payload missing subject identifier")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or user.status == "SUSPENDED" or user.status == "DEACTIVATED":
        raise UnauthorizedException("User account not found or deactivated")

    return user


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Dependency that returns current user if token present, or None for guest."""
    if not credentials or not credentials.credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except UnauthorizedException:
        return None


def require_role(required_role: str):
    """Enforce specific role requirements (e.g. SELLER, MODERATOR, ADMIN)."""

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_roles = [r.role_name for r in current_user.roles]
        # Admin can access everything
        if "ADMIN" in user_roles:
            return current_user
        if required_role not in user_roles:
            raise ForbiddenException(f"Action requires '{required_role}' role privileges")
        return current_user

    return role_checker

