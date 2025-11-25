"""Tests for photo endpoints."""
import io

import pytest
from fastapi import status
from PIL import Image


def create_test_image() -> io.BytesIO:
    """Create a test image file."""
    img = Image.new("RGB", (100, 100), color="red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="JPEG")
    img_bytes.seek(0)
    return img_bytes


def test_upload_photo(client):
    """Test photo upload."""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123",
        },
    )
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpass123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Upload photo
    img_bytes = create_test_image()
    response = client.post(
        "/api/v1/photos/upload",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["filename"] == "test.jpg"
    assert "file_path" in data
    assert data["uploaded_by_user_id"] > 0


def test_list_photos(client):
    """Test listing photos."""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123",
        },
    )
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpass123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Upload a photo
    img_bytes = create_test_image()
    upload_response = client.post(
        "/api/v1/photos/upload",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    photo_id = upload_response.json()["id"]
    
    # List photos
    response = client.get(
        "/api/v1/photos/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert any(p["id"] == photo_id for p in data)


def test_get_photo(client):
    """Test getting a specific photo."""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123",
        },
    )
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpass123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Upload a photo
    img_bytes = create_test_image()
    upload_response = client.post(
        "/api/v1/photos/upload",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    photo_id = upload_response.json()["id"]
    
    # Get photo
    response = client.get(
        f"/api/v1/photos/{photo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == photo_id


def test_delete_photo(client):
    """Test deleting a photo."""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123",
        },
    )
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpass123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Upload a photo
    img_bytes = create_test_image()
    upload_response = client.post(
        "/api/v1/photos/upload",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    photo_id = upload_response.json()["id"]
    
    # Delete photo
    response = client.delete(
        f"/api/v1/photos/{photo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verify photo is deleted
    get_response = client.get(
        f"/api/v1/photos/{photo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_response.status_code == status.HTTP_404_NOT_FOUND

