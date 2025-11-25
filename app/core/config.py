"""Application configuration using Pydantic settings."""
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Environment
    ENVIRONMENT: Literal["development", "production"] = "development"
    DEBUG: bool = True

    # API
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Photo Management API"

    # Database
    DATABASE_URL: str = "sqlite:///./photo_management.db"
    # For PostgreSQL: "postgresql://user:password@localhost/dbname"

    # CORS
    CORS_ORIGINS: str | list[str] = "http://localhost:3000,http://localhost:8000"
    
    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS_ORIGINS into a list, handling both string and list formats."""
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # JWT Authentication
    SECRET_KEY: str = "your-secret-key-change-this-in-production-use-env-variable"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Password Reset
    PASSWORD_RESET_TOKEN_EXPIRE_HOURS: int = 1

    # File Upload - S3/MinIO Storage
    USE_S3_STORAGE: bool = False
    S3_ENDPOINT_URL: str | None = None
    S3_ACCESS_KEY_ID: str | None = None
    S3_SECRET_ACCESS_KEY: str | None = None
    MINIO_ROOT_USER: str | None = None
    MINIO_ROOT_PASSWORD: str | None = None
    S3_BUCKET_NAME: str = "photos"
    S3_REGION: str = "us-east-1"
    S3_USE_SSL: bool = True
    S3_VERIFY_SSL: bool = True

    # File Upload - Local Storage (fallback)
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50 MB for photos
    ALLOWED_EXTENSIONS: set[str] = {
        "jpg", "jpeg", "png", "gif", "webp", "heic", "heif",
    }

    # OpenAI GPT Configuration
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-5"  # GPT-5.0 when available, fallback to gpt-4o
    OPENAI_MAX_TOKENS: int = 200

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()

