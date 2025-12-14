"""Health check endpoint."""

from fastapi import APIRouter

from ...models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns the current status of the API.
    Use this to verify the server is running.
    """
    return HealthResponse(
        status="ok",
        service="voxmood",
        version="0.1.0",
    )
