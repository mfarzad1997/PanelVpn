"""Backend health check endpoint."""

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    service: str


@router.get("/health", response_model=HealthResponse, summary="Backend health check")
def get_health() -> HealthResponse:
    """Returns service status for Docker health checks."""
    return HealthResponse(status="ok", service="panelvpn-backend")
