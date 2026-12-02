from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.common.openapi import OpenAPIOperation, register_operation
from src.common.responses import ApiResponse, ok_response
from src.common.validation import validate_body, validate_path, validate_query
from src.config.env import settings
from src.modules.example.schemas import (
    ExampleCreate,
    ExampleOut,
    ExamplePathParams,
    ExampleQueryParams,
    ExampleUpdate,
)
from src.modules.example.service import example_service


async def list_examples(request: Request) -> JSONResponse:
    """List examples with optional filtering and pagination."""
    query = validate_query(request, ExampleQueryParams)
    items = example_service.list_examples(
        is_active=query.is_active,
        limit=query.limit,
        offset=query.offset,
    )
    return ok_response(data=items, message="Examples retrieved")


async def get_example(request: Request) -> JSONResponse:
    """Retrieve a single example by UUID."""
    path = validate_path(request, ExamplePathParams)
    item = example_service.get_example(path.example_id)
    return ok_response(data=item, message="Example retrieved")


async def create_example(request: Request) -> JSONResponse:
    """Create a new example."""
    body = await validate_body(request, ExampleCreate)
    item = example_service.create_example(body)
    return ok_response(data=item, message="Example created", status_code=201)


async def update_example(request: Request) -> JSONResponse:
    """Partially update an existing example."""
    path = validate_path(request, ExamplePathParams)
    body = await validate_body(request, ExampleUpdate)
    item = example_service.update_example(path.example_id, body)
    return ok_response(data=item, message="Example updated")


async def delete_example(request: Request) -> JSONResponse:
    """Delete an example by UUID."""
    path = validate_path(request, ExamplePathParams)
    deleted_id = example_service.delete_example(path.example_id)
    return ok_response(data={"id": str(deleted_id)}, message="Example deleted")


_BASE = f"{settings.API_PREFIX}/examples"

register_operation(
    OpenAPIOperation(
        path=_BASE,
        method="GET",
        summary="List examples",
        tags=["Examples"],
        query_model=ExampleQueryParams,
        response_model=ApiResponse[list[ExampleOut]],
        status_code=200,
    )
)
register_operation(
    OpenAPIOperation(
        path=f"{_BASE}/{{example_id}}",
        method="GET",
        summary="Get example by ID",
        tags=["Examples"],
        path_model=ExamplePathParams,
        response_model=ApiResponse[ExampleOut],
        status_code=200,
    )
)
register_operation(
    OpenAPIOperation(
        path=_BASE,
        method="POST",
        summary="Create example",
        tags=["Examples"],
        request_model=ExampleCreate,
        response_model=ApiResponse[ExampleOut],
        status_code=201,
    )
)
register_operation(
    OpenAPIOperation(
        path=f"{_BASE}/{{example_id}}",
        method="PATCH",
        summary="Update example",
        tags=["Examples"],
        path_model=ExamplePathParams,
        request_model=ExampleUpdate,
        response_model=ApiResponse[ExampleOut],
        status_code=200,
    )
)
register_operation(
    OpenAPIOperation(
        path=f"{_BASE}/{{example_id}}",
        method="DELETE",
        summary="Delete example",
        tags=["Examples"],
        path_model=ExamplePathParams,
        response_model=ApiResponse[dict[str, str]],
        status_code=200,
    )
)

example_routes: list[Route] = [
    Route("/examples", list_examples, methods=["GET"]),
    Route("/examples", create_example, methods=["POST"]),
    Route("/examples/{example_id:uuid}", get_example, methods=["GET"]),
    Route("/examples/{example_id:uuid}", update_example, methods=["PATCH"]),
    Route("/examples/{example_id:uuid}", delete_example, methods=["DELETE"]),
]
