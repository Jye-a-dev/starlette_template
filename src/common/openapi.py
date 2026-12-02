from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from src.config.env import settings


@dataclass(frozen=True, slots=True)
class OpenAPIOperation:
    """Metadata describing a single HTTP operation for OpenAPI 3.1 generation."""

    path: str
    method: str
    summary: str
    tags: list[str] = field(default_factory=list)
    description: str = ""
    request_model: type[BaseModel] | None = None
    query_model: type[BaseModel] | None = None
    path_model: type[BaseModel] | None = None
    response_model: type[BaseModel] | None = None
    status_code: int = 200
    secured: bool = True


_OPERATIONS: list[OpenAPIOperation] = []


def register_operation(operation: OpenAPIOperation) -> None:
    """Register an endpoint operation for OpenAPI 3.1 spec generation."""
    _OPERATIONS.append(operation)


def _extract_schema(
    model: type[BaseModel],
    schemas: dict[str, Any],
) -> dict[str, Any]:
    raw_schema = model.model_json_schema(ref_template="#/components/schemas/{model}")
    defs = raw_schema.pop("$defs", None)
    if isinstance(defs, dict):
        for def_name, def_schema in defs.items():
            schemas[def_name] = def_schema
    schema_name = raw_schema.get("title", model.__name__).replace("[", "_").replace("]", "")
    schemas[schema_name] = raw_schema
    return {"$ref": f"#/components/schemas/{schema_name}"}


def _model_to_parameters(
    model: type[BaseModel],
    location: str,
    schemas: dict[str, Any],
) -> list[dict[str, Any]]:
    raw_schema = model.model_json_schema(ref_template="#/components/schemas/{model}")
    defs = raw_schema.pop("$defs", None)
    if isinstance(defs, dict):
        for def_name, def_schema in defs.items():
            schemas[def_name] = def_schema
    properties: dict[str, Any] = raw_schema.get("properties", {})
    required_fields = set(raw_schema.get("required", []))
    params: list[dict[str, Any]] = []
    for prop_name, prop_schema in properties.items():
        params.append(
            {
                "name": prop_name,
                "in": location,
                "required": True if location == "path" else (prop_name in required_fields),
                "schema": prop_schema,
            }
        )
    return params


def build_openapi_spec() -> dict[str, Any]:
    """Build OpenAPI 3.1.0 specification from registered operations and Pydantic v2 models."""
    schemas: dict[str, Any] = {}
    paths: dict[str, dict[str, Any]] = {}

    for op in _OPERATIONS:
        path_item = paths.setdefault(op.path, {})
        parameters: list[dict[str, Any]] = []
        if op.path_model is not None:
            parameters.extend(_model_to_parameters(op.path_model, "path", schemas))
        if op.query_model is not None:
            parameters.extend(_model_to_parameters(op.query_model, "query", schemas))

        operation_obj: dict[str, Any] = {
            "summary": op.summary,
            "description": op.description or op.summary,
            "tags": op.tags or ["default"],
            "responses": {},
        }
        if parameters:
            operation_obj["parameters"] = parameters

        if op.request_model is not None:
            req_ref = _extract_schema(op.request_model, schemas)
            operation_obj["requestBody"] = {
                "required": True,
                "content": {"application/json": {"schema": req_ref}},
            }

        if op.response_model is not None:
            resp_ref = _extract_schema(op.response_model, schemas)
            operation_obj["responses"][str(op.status_code)] = {
                "description": "Successful response",
                "content": {"application/json": {"schema": resp_ref}},
            }
        else:
            operation_obj["responses"][str(op.status_code)] = {"description": "Successful response"}

        if op.secured:
            operation_obj["security"] = [{"BearerAuth": []}]

        path_item[op.method.lower()] = operation_obj

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Starlette Template API",
            "version": "0.1.0",
            "description": "Production-ready Starlette API with Pydantic v2 and OpenAPI 3.1.",
        },
        "servers": [{"url": settings.APP_URL, "description": settings.APP_ENV}],
        "paths": paths,
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                }
            },
            "schemas": schemas,
        },
        "security": [{"BearerAuth": []}],
    }


async def openapi_json_endpoint(_request: Request) -> JSONResponse:
    """Serve OpenAPI 3.1 JSON specification."""
    return JSONResponse(content=build_openapi_spec())


async def swagger_ui_endpoint(_request: Request) -> HTMLResponse:
    """Serve Swagger UI configured with BearerAuth and OpenAPI JSON."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Starlette Template API - Swagger UI</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css" />
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.onload = () => {
      window.ui = SwaggerUIBundle({
        url: "/openapi.json",
        dom_id: "#swagger-ui",
        deepLinking: true,
        persistAuthorization: true,
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIBundle.SwaggerUIStandalonePreset],
      });
    };
  </script>
</body>
</html>"""
    return HTMLResponse(content=html)


def get_openapi_routes() -> list[Route]:
    """Return Swagger UI and OpenAPI JSON routes."""
    return [
        Route("/openapi.json", openapi_json_endpoint, methods=["GET"], include_in_schema=False),
        Route("/docs-json", openapi_json_endpoint, methods=["GET"], include_in_schema=False),
        Route(settings.SWAGGER_PATH, swagger_ui_endpoint, methods=["GET"], include_in_schema=False),
    ]
