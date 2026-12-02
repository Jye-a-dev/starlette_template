from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings validated fail-fast from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    PORT: int = Field(default=3000, ge=1, le=65535)
    APP_ENV: Literal["development", "production", "test"] = "development"
    APP_URL: str = "http://localhost:3000"
    API_PREFIX: str = "/api"
    SWAGGER_PATH: str = "/docs"
    CORS_ORIGIN: str = "*"
    RATE_LIMIT_MAX: int = Field(default=100, ge=1)
    RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60, ge=1)
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("API_PREFIX", "SWAGGER_PATH")
    @classmethod
    def normalize_path(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            return "/"
        if not stripped.startswith("/"):
            stripped = f"/{stripped}"
        if len(stripped) > 1 and stripped.endswith("/"):
            stripped = stripped.rstrip("/")
        return stripped

    @property
    def cors_origins_list(self) -> list[str]:
        origins = [origin.strip() for origin in self.CORS_ORIGIN.split(",") if origin.strip()]
        return origins or ["*"]

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached validated Settings instance."""
    return Settings()


# Fail-fast validation at module import time
settings: Settings = get_settings()
