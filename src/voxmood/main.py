"""FastAPI application entry point."""

from fastapi import FastAPI

from .api.routes import api_router
from .config import settings

# Create FastAPI application
app = FastAPI(
    title="VoxMood",
    description="AI-powered voice tone and emotion analysis API",
    version="0.1.0",
    docs_url="/docs",      # Swagger UI at /docs
    redoc_url="/redoc",    # ReDoc at /redoc
)

# Include API routes with version prefix
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root() -> dict:
    """Root endpoint with API info."""
    return {
        "name": "VoxMood API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
