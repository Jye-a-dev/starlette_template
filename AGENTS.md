# AGENTS.md

## Project Overview

Production-ready Starlette ASGI template using Python 3.12+, `uv`, Pydantic v2, and OpenAPI 3.1.

## Architecture

- `src/config/env.py`: Fail-fast `.env` validation via `pydantic-settings`.
- `src/common/`: `ApiResponse[T]`, `EXCEPTION_HANDLERS`, structured JSON logger (`X-Request-ID`), `CORSMiddleware`, `SecurityHeadersMiddleware`, `RateLimitMiddleware`, `validation.py` helpers, and OpenAPI 3.1 + Swagger UI generator.
- `src/modules/<feature>/`: Modular feature packages (`routes.py`, `service.py`, `schemas.py`, `models.py`) mounted under `API_PREFIX`.
- `src/main.py`: `lifespan` async context manager, `create_app()`, and cross-platform `uvicorn` entrypoint.

## Coding Standards

- Strictly typed Python (`mypy --strict` + `pydantic.mypy`); no `Any` unless justified.
- Pydantic v2 only (`ConfigDict`, `model_validate`, `model_dump`, `model_json_schema`); never use `.dict()` or `@validator`.
- Modern Starlette `lifespan` context manager only; never use `@app.on_event`.
- Wrap all HTTP responses with `ok_response` / `error_response` (`ApiResponse[T]`).
- Register every endpoint with `register_operation(OpenAPIOperation(...))` for `/docs`, `/docs-json`, and `/openapi.json`.

## Verification Commands

- `npm run type-check` (`uv run mypy src`)
- `npm run lint` (`uv run ruff check src`)
- `npm run build` (`uv run python -m compileall src`)
- `npm run dev` / `npm run start`
