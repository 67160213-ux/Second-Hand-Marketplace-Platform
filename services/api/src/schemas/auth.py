from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Argon2id compliant password")
    display_name: str = Field(..., min_length=2, max_length=64)
    phone: Optional[str] = Field(None, max_length=32)
    province: str = Field("Bangkok", max_length=64)
    district: str = Field("Pathum Wan", max_length=64)
    pdpa_consent: bool = Field(..., description="Must explicitly consent to PDPA")


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    roles: List[str]


class UserProfileResponse(BaseModel):
    id: str
    email: str
    display_name: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    province: str
    district: str
    rating_average: float
    rating_count: int
    status: str
    roles: List[str]
    is_email_verified: bool
    created_at: datetime


class UserProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = Field(None, min_length=2, max_length=64)
    full_name: Optional[str] = Field(None, max_length=128)
    avatar_url: Optional[str] = Field(None, max_length=512)
    bio: Optional[str] = Field(None, max_length=1000)
    province: Optional[str] = Field(None, max_length=64)
    district: Optional[str] = Field(None, max_length=64)

