from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ExampleCreate(BaseModel):
    """DTO for creating an example item."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool = True


class ExampleUpdate(BaseModel):
    """DTO for partially updating an example item."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class ExampleOut(BaseModel):
    """Serialized example item returned in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ExamplePathParams(BaseModel):
    """Path parameters for single-example endpoints."""

    model_config = ConfigDict(extra="forbid")

    example_id: UUID


class ExampleQueryParams(BaseModel):
    """Query parameters for listing examples."""

    model_config = ConfigDict(extra="forbid")

    is_active: bool | None = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
