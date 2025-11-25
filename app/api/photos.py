"""Photos API routes."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session

from app.core.ai import generate_photo_description
from app.core.config import settings
from app.core.dependencies import get_current_active_user
from app.core.exif import extract_exif_data
from app.core.storage import (
    delete_file,
    get_file_content,
    get_file_path,
    get_mime_type,
    get_s3_url,
    save_uploaded_file,
)
from app.db import get_db
from app.models.photo import Photo
from app.models.user import User
from app.schemas.photo import PhotoCreate, PhotoResponse, PhotoUpdate

router = APIRouter(prefix="/photos", tags=["photos"])


@router.post(
    "/upload",
    response_model=PhotoResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_photo(
    file: UploadFile,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Upload a photo with EXIF extraction and AI description generation."""
    # Read file content for processing
    file_content = file.file.read()
    file.file.seek(0)  # Reset file pointer for storage
    
    # Save file to storage
    try:
        file_path, file_size = save_uploaded_file(file, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    
    # Extract EXIF data
    exif_data = extract_exif_data(file_content)
    
    # Generate AI description
    ai_description = generate_photo_description(file_content, file.filename or "")
    
    # Get MIME type
    mime_type = get_mime_type(file.filename or "")
    
    # Create photo record
    photo = Photo(
        filename=file.filename or "unnamed",
        file_path=file_path,
        file_size=file_size,
        mime_type=mime_type,
        latitude=exif_data.get("latitude"),
        longitude=exif_data.get("longitude"),
        ai_description=ai_description,
        uploaded_by_user_id=current_user.id,
        camera_make=exif_data.get("camera_make"),
        camera_model=exif_data.get("camera_model"),
        date_taken=exif_data.get("date_taken"),
    )
    
    db.add(photo)
    db.commit()
    db.refresh(photo)
    
    return photo


@router.get("/", response_model=list[PhotoResponse])
def list_photos(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """List all photos uploaded by the current user."""
    photos = (
        db.query(Photo)
        .filter(Photo.uploaded_by_user_id == current_user.id)
        .order_by(Photo.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return photos


@router.get("/{photo_id}", response_model=PhotoResponse)
def get_photo(
    photo_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get a specific photo."""
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.uploaded_by_user_id == current_user.id,
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo with id {photo_id} not found",
        )
    
    return photo


@router.get("/{photo_id}/download")
def download_photo(
    photo_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Download a photo file."""
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.uploaded_by_user_id == current_user.id,
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo with id {photo_id} not found",
        )
    
    # Handle S3 storage
    if settings.USE_S3_STORAGE:
        try:
            file_content = get_file_content(photo.file_path)
            return Response(
                content=file_content,
                media_type=photo.mime_type or "image/jpeg",
                headers={
                    "Content-Disposition": f'inline; filename="{photo.filename}"',
                },
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to download file: {str(e)}",
            ) from e
    
    # Handle local storage
    try:
        file_path = get_file_path(photo.file_path)
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found on disk",
            )
        
        return FileResponse(
            path=str(file_path),
            filename=photo.filename,
            media_type=photo.mime_type or "image/jpeg",
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Storage configuration error",
        )


@router.get("/{photo_id}/url")
def get_photo_url(
    photo_id: int,
    expires_in: int = 3600,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Get a presigned URL for a photo (S3 only)."""
    if not settings.USE_S3_STORAGE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Presigned URLs are only available for S3 storage",
        )
    
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.uploaded_by_user_id == current_user.id,
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo with id {photo_id} not found",
        )
    
    try:
        url = get_s3_url(photo.file_path, expires_in=expires_in)
        return {"url": url, "expires_in": expires_in}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate URL: {str(e)}",
        ) from e


@router.put("/{photo_id}", response_model=PhotoResponse)
def update_photo(
    photo_id: int,
    photo_update: PhotoUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update a photo's metadata."""
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.uploaded_by_user_id == current_user.id,
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo with id {photo_id} not found",
        )
    
    # Update fields
    if photo_update.ai_description is not None:
        photo.ai_description = photo_update.ai_description
    if photo_update.latitude is not None:
        photo.latitude = photo_update.latitude
    if photo_update.longitude is not None:
        photo.longitude = photo_update.longitude
    
    db.commit()
    db.refresh(photo)
    
    return photo


@router.delete("/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(
    photo_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete a photo."""
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.uploaded_by_user_id == current_user.id,
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo with id {photo_id} not found",
        )
    
    # Delete file from storage
    try:
        delete_file(photo.file_path)
    except Exception:
        pass  # Log error but continue with database deletion
    
    # Delete photo record
    db.delete(photo)
    db.commit()
    return None

