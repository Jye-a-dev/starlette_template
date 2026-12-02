from pydantic import BaseModel, ConfigDict
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.common.openapi import OpenAPIOperation, register_operation
from src.common.responses import ApiResponse, ok_response
from src.config.env import settings


class HealthStatus(BaseModel):
    """Health check payload."""

    model_config = ConfigDict(from_attributes=True)

    status: str
    environment: str
    version: str


async def health_check(_request: Request) -> JSONResponse:
    """Return service health status."""
    payload = HealthStatus(
        status="ok",
        environment=settings.APP_ENV,
        version="0.1.0",
    )
    return ok_response(data=payload, message="Service is healthy")


register_operation(
    OpenAPIOperation(
        path=f"{settings.API_PREFIX}/health",
        method="GET",
        summary="Health check",
        description="Verify service availability and runtime environment.",
        tags=["Health"],
        response_model=ApiResponse[HealthStatus],
        status_code=200,
        secured=False,
    )
)

health_routes: list[Route] = [
    Route("/health", health_check, methods=["GET"]),
]
