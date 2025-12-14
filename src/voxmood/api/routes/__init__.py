"""API routes module."""

from fastapi import APIRouter

from .analyze import router as analyze_router
from .health import router as health_router

# Main API router that includes all route modules
api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(analyze_router, tags=["analysis"])
