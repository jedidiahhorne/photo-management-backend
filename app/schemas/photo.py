"""Photo schemas."""
from datetime import datetime

from pydantic import BaseModel


class PhotoBase(BaseModel):
    """Base photo schema."""

    filename: str
    latitude: float | None = None
    longitude: float | None = None
    ai_description: str | None = None


class PhotoCreate(BaseModel):
    """Schema for creating a photo (used internally)."""

    filename: str
    file_path: str
    file_size: int | None = None
    mime_type: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    ai_description: str | None = None
    camera_make: str | None = None
    camera_model: str | None = None
    date_taken: str | None = None


class PhotoUpdate(BaseModel):
    """Schema for updating a photo."""

    ai_description: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class PhotoResponse(BaseModel):
    """Schema for photo response."""

    id: int
    filename: str
    file_path: str
    file_size: int | None
    mime_type: str | None
    latitude: float | None
    longitude: float | None
    ai_description: str | None
    uploaded_by_user_id: int
    camera_make: str | None
    camera_model: str | None
    date_taken: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

