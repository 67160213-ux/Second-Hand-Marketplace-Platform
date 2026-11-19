import json
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Core application settings loaded from environment variables."""

    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    PROJECT_NAME: str = "2HandToYou"
    API_V1_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = "2handtoyou-insecure-dev-key-change-in-production-1234567890abcdef"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./handtoyou_dev.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # S3 / MinIO Storage
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_PUBLIC_URL: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "handtoyou-media"
    S3_SECURE_BUCKET_NAME: str = "handtoyou-kyc"
    S3_REGION: str = "ap-southeast-1"

    # CORS
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["http://localhost:3000"]

    # AI Configuration
    AI_SERVICE_URL: str = "http://localhost:8001"
    OLLAMA_BASE_URL: str = "http://host.docker.internal:11434"
    LOCAL_LLM_MODEL: str = "qwen2.5:3b"
    LOCAL_VISION_MODEL: str = "moondream"
    AI_PROVIDER_MODE: str = "hybrid"  # local | hybrid | cloud
    ENABLE_LOCAL_MODELS: bool = True
    GEMINI_API_KEY: str = ""
    HUGGINGFACE_API_TOKEN: str = ""

    # Platform Defaults
    PUBLIC_API_URL: str = "http://localhost:8000"
    DEFAULT_CURRENCY: str = "THB"
    PLATFORM_FEE_PERCENTAGE: float = 2.5
    PDPA_CONSENT_VERSION: str = "1.0"

    # Optional External Integrations (Plug-in via .env for Production)
    SLIPOK_BRANCH_ID: str = ""
    SLIPOK_API_KEY: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@handtoyou.local"
    THAILAND_POST_API_KEY: str = ""
    SMS_WEBHOOK_URL: str = ""
    BANK_WEBHOOK_SECRET: str = "handtoyou-bank-webhook-secret"

    # Cloud Object Storage (S3 / Cloudflare R2 / MinIO - falls back to local disk when empty)
    S3_ENDPOINT_URL: str = ""
    S3_BUCKET: str = ""
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_PUBLIC_BASE_URL: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()

