from typing import Any, List, Optional
from fastapi import HTTPException, status


class MarketplaceException(HTTPException):
    """Base exception for marketplace domain errors."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Optional[List[dict]] = None,
    ):
        self.code = code
        self.message = message
        self.details = details or []
        super().__init__(
            status_code=status_code,
            detail={
                "code": code,
                "message": message,
                "details": self.details,
            },
        )


class UnauthorizedException(MarketplaceException):
    def __init__(self, message: str = "Authentication credentials required or invalid"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message=message,
        )


class ForbiddenException(MarketplaceException):
    def __init__(self, message: str = "Access forbidden for this role or action"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
            message=message,
        )


class NotFoundException(MarketplaceException):
    def __init__(self, entity: str = "Resource", identifier: Optional[Any] = None):
        msg = f"{entity} not found"
        if identifier:
            msg += f" (ID: {identifier})"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            message=msg,
        )


class ConflictException(MarketplaceException):
    def __init__(self, message: str = "Conflict with existing resource"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            code="CONFLICT",
            message=message,
        )


class ValidationException(MarketplaceException):
    def __init__(self, message: str = "Validation failed", details: Optional[List[dict]] = None):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="VALIDATION_FAILED",
            message=message,
            details=details,
        )

