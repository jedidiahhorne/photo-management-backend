"""Authentication schemas."""
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    """Token response schema."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token data schema."""

    user_id: int | None = None


class LoginRequest(BaseModel):
    """Login request schema."""

    username: str
    password: str


class RegisterRequest(BaseModel):
    """Registration request schema."""

    email: EmailStr
    username: str
    password: str
    full_name: str | None = None

