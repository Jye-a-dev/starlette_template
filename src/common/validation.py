import json

from pydantic import BaseModel
from starlette.requests import Request

from src.common.exceptions import BadRequestError


async def validate_body[TModel: BaseModel](request: Request, model: type[TModel]) -> TModel:
    """Parse JSON request body and validate against a Pydantic v2 model."""
    try:
        raw_body = await request.body()
        if not raw_body:
            raise BadRequestError("Request body is required")
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise BadRequestError("Invalid JSON payload") from exc
    return model.model_validate(payload)


def validate_query[TModel: BaseModel](request: Request, model: type[TModel]) -> TModel:
    """Validate query parameters against a Pydantic v2 model."""
    return model.model_validate(dict(request.query_params))


def validate_path[TModel: BaseModel](request: Request, model: type[TModel]) -> TModel:
    """Validate path parameters against a Pydantic v2 model."""
    return model.model_validate(dict(request.path_params))
