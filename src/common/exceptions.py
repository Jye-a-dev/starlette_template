from typing import Any

from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from src.common.logger import logger
from src.common.responses import error_response


class AppException(Exception):
    """Base application exception with HTTP status and optional details."""

    def __init__(self, message: str, status_code: int = 400, details: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


class BadRequestError(AppException):
    """400 Bad Request."""

    def __init__(self, message: str = "Bad request", details: Any = None) -> None:
        super().__init__(message=message, status_code=400, details=details)


class NotFoundError(AppException):
    """404 Not Found."""

    def __init__(self, message: str = "Resource not found", details: Any = None) -> None:
        super().__init__(message=message, status_code=404, details=details)


async def app_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppException)
    return error_response(message=exc.message, status_code=exc.status_code, data=exc.details)


async def http_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    return error_response(message=str(exc.detail), status_code=exc.status_code)


async def validation_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, ValidationError)
    return error_response(
        message="Validation failed",
        status_code=422,
        data=exc.errors(include_url=False),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled server error",
        extra={"extra_fields": {"method": request.method, "path": request.url.path}},
        exc_info=exc,
    )
    return error_response(message="Internal server error", status_code=500)


EXCEPTION_HANDLERS: dict[Any, Any] = {
    AppException: app_exception_handler,
    StarletteHTTPException: http_exception_handler,
    ValidationError: validation_exception_handler,
    Exception: unhandled_exception_handler,
}
