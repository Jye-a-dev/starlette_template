import argparse
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import BaseRoute, Mount

from src.common.exceptions import EXCEPTION_HANDLERS
from src.common.logger import configure_logging, logger
from src.common.middleware import (
    RateLimitMiddleware,
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware,
)
from src.common.openapi import get_openapi_routes
from src.config.env import settings
from src.modules.example import example_routes
from src.modules.health import health_routes


@asynccontextmanager
async def lifespan(_app: Starlette) -> AsyncIterator[None]:
    """Manage application startup and shutdown lifecycle."""
    configure_logging(settings.LOG_LEVEL)
    logger.info(
        "Application starting",
        extra={
            "extra_fields": {
                "app_env": settings.APP_ENV,
                "port": settings.PORT,
                "api_prefix": settings.API_PREFIX,
                "swagger_path": settings.SWAGGER_PATH,
            }
        },
    )
    yield
    logger.info("Application shutting down")


def create_app() -> Starlette:
    """Create and configure the Starlette ASGI application."""
    routes: list[BaseRoute] = [
        Mount(settings.API_PREFIX, routes=[*health_routes, *example_routes]),
        *get_openapi_routes(),
    ]

    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins_list,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        ),
        Middleware(
            SecurityHeadersMiddleware,
            is_production=settings.APP_ENV == "production",
            swagger_path=settings.SWAGGER_PATH,
        ),
        Middleware(
            RateLimitMiddleware,
            max_requests=settings.RATE_LIMIT_MAX,
            window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
        ),
        Middleware(RequestLoggingMiddleware),
    ]

    return Starlette(
        debug=settings.is_development,
        routes=routes,
        middleware=middleware,
        exception_handlers=EXCEPTION_HANDLERS,
        lifespan=lifespan,
    )


app: Starlette = create_app()


def main() -> None:
    """CLI entrypoint compatible with both Windows and Unix npm scripts."""
    parser = argparse.ArgumentParser(description="Run Starlette Template server")
    parser.add_argument(
        "--reload",
        action=argparse.BooleanOptionalAction,
        default=settings.is_development,
        help="Enable or disable auto-reload",
    )
    args = parser.parse_args()

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=bool(args.reload),
    )


if __name__ == "__main__":
    main()
