"""Main API router."""
from fastapi import APIRouter

from app.api import auth, photos

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(photos.router)

