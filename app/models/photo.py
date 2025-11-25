"""Photo model."""
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Photo(Base):
    """Photo model for storing photo metadata."""

    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)  # Path to stored file (S3 key or local path)
    file_size = Column(Integer, nullable=True)  # Size in bytes
    mime_type = Column(String(100), nullable=True)  # MIME type (e.g., image/jpeg)
    
    # GPS coordinates from EXIF
    latitude = Column(Float, nullable=True, index=True)
    longitude = Column(Float, nullable=True, index=True)
    
    # AI-generated description
    ai_description = Column(Text, nullable=True)
    
    # User who uploaded the photo
    uploaded_by_user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Additional EXIF metadata (stored as JSON string or separate fields)
    camera_make = Column(String(100), nullable=True)
    camera_model = Column(String(100), nullable=True)
    date_taken = Column(String(50), nullable=True)  # EXIF DateTimeOriginal
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    uploader = relationship("User", back_populates="photos")

    def get_file_size_mb(self) -> float:
        """Get file size in megabytes."""
        if self.file_size:
            return round(self.file_size / (1024 * 1024), 2)
        return 0.0

    def has_location(self) -> bool:
        """Check if photo has GPS coordinates."""
        return self.latitude is not None and self.longitude is not None

    def __repr__(self):
        return f"<Photo(id={self.id}, filename='{self.filename}', uploaded_by={self.uploaded_by_user_id})>"

