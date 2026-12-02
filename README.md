# Starlette Template

Template dự án **Starlette** chuẩn production với Python 3.12+, quản lý dependency bằng `uv`, kiểm tra kiểu nghiêm ngặt (`mypy --strict`), bảo mật middleware, OpenAPI 3.1 + Swagger UI (`BearerAuth`), và bộ công cụ Git hooks (`husky`, `lint-staged`, `commitlint`, `prettier`).

## Phiên bản công nghệ (từ `pyproject.toml` & `uv.lock`)

- **Python**: `>=3.12` (`.python-version`: `3.12`, môi trường lock: `3.12.16`)
- **Node.js**: `22` (`.nvmrc`)
- **Starlette**: `1.10.0` (`starlette>=0.45.0`)
- **Uvicorn**: `0.55.0` (`uvicorn[standard]>=0.32.0`)
- **Pydantic**: `2.14.4` (`pydantic>=2.0`)
- **Pydantic Settings**: `2.16.3` (`pydantic-settings>=2.6.0`)
- **Mypy**: `2.4.1` (`mypy>=1.13.0`, chế độ `strict = true`)
- **Ruff**: `0.17.6` (`ruff>=0.8.0`)

## Cấu trúc thư mục

```text
starlette_template/
├── .github/pull_request_template.md
├── .husky/
├── .vscode/
├── src/
│   ├── config/env.py          # Validate .env fail-fast với pydantic-settings
│   ├── common/
│   │   ├── exceptions.py      # AppException & centralized exception handlers
│   │   ├── logger.py          # Structured JSON logger với X-Request-ID
│   │   ├── middleware.py      # RequestLogging, SecurityHeaders, RateLimit
│   │   ├── openapi.py         # OpenAPI 3.1 generator, /docs-json, /openapi.json, Swagger UI
│   │   ├── responses.py       # ApiResponse[T] thống nhất
│   │   └── validation.py      # Helper validate body/query/path bằng Pydantic v2
│   ├── modules/
│   │   ├── health/routes.py   # GET /api/health
│   │   └── example/           # CRUD /api/examples (routes, service, schemas, models)
│   └── main.py                # Lifespan async context manager & uvicorn entrypoint
├── .env.example
├── .nvmrc
├── .python-version
├── package.json
└── pyproject.toml
```

## Cài đặt & Chạy ứng dụng

```bash
cp .env.example .env
uv sync
npm install
npm run dev
```

- **Swagger UI**: `http://localhost:3000/docs`
- **OpenAPI 3.1 JSON**: `http://localhost:3000/openapi.json` và `http://localhost:3000/docs-json`
- **Health Check**: `GET http://localhost:3000/api/health`
- **Example CRUD**: `/api/examples` (`GET`, `GET /{id}`, `POST`, `PATCH /{id}`, `DELETE /{id}`)

## Lệnh kiểm tra chất lượng

```bash
npm run type-check   # uv run mypy src
npm run lint         # uv run ruff check src
npm run format       # uv run ruff format src && npx prettier --write .
npm run build        # uv run python -m compileall src
npm run start        # Chạy production không reload
```
