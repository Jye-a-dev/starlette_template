from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from starlette.responses import JSONResponse


class ApiResponse[T](BaseModel):
    """Unified API response envelope."""

    model_config = ConfigDict(from_attributes=True)

    success: bool = True
    data: T | None = None
    message: str = "OK"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


def ok_response[T](
    data: T | None = None,
    message: str = "OK",
    status_code: int = 200,
) -> JSONResponse:
    """Build a JSONResponse wrapped in ApiResponse."""
    payload = ApiResponse[T](success=True, data=data, message=message)
    return JSONResponse(content=payload.model_dump(mode="json"), status_code=status_code)


def error_response(
    message: str,
    status_code: int = 400,
    data: Any = None,
) -> JSONResponse:
    """Build an error JSONResponse wrapped in ApiResponse."""
    payload = ApiResponse[Any](success=False, data=data, message=message)
    return JSONResponse(content=payload.model_dump(mode="json"), status_code=status_code)
