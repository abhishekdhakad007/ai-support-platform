# CLAUDE.md — AI Assistant Guide

This file is the entry point for any AI agent (Claude Code or otherwise) working in this repo. Read it before touching code.

## Project: AI Support Platform

Multi-tenant SaaS. Eventually: Telegram / WhatsApp / Web Chat, RAG, AI Agents, analytics. **Sprint 1 = foundation only.**

## Repo map

| Path | Purpose |
|---|---|
| `backend/app/main.py` | FastAPI entrypoint; `create_app()` factory |
| `backend/app/core/config.py` | All env-driven settings (pydantic-settings) |
| `backend/app/core/logging.py` | structlog configuration (JSON, request-bound) |
| `backend/app/db/session.py` | SQLAlchemy `engine` + `SessionLocal` |
| `backend/app/db/base.py` | Declarative `Base` — all models inherit from here |
| `backend/app/api/v1/router.py` | v1 API aggregator |
| `backend/app/api/v1/health.py` | `/health` liveness + readiness |
| `backend/app/tenants/` | Multi-tenant primitives (current_tenant context) |
| `backend/app/models/` | SQLAlchemy ORM models |
| `backend/app/schemas/` | Pydantic v2 request/response schemas |
| `backend/app/services/` | Business logic services |
| `backend/app/ai/` | LLM provider abstractions (Anthropic, OpenAI, etc.) |
| `backend/app/rag/` | Retrieval-Augmented Generation (Qdrant client) |
| `backend/app/auth/` | Auth strategies (JWT, API keys) |
| `backend/app/channels/` | Channel adapters (Telegram, WhatsApp, Web) |
| `backend/alembic/` | Database migrations |

## Conventions

- **SOLID**, small focused modules, type hints everywhere.
- **No hardcoded values.** Anything configurable lives in `core/config.py`.
- **Dependency injection** via FastAPI `Depends` — never instantiate clients at module level.
- **Pydantic v2** for IO; **Pydantic schemas** live in `app/schemas/`, not inside models.
- **Migrations**: every model change ships with an Alembic revision.
- **Multi-tenancy**: every business table has `tenant_id`. Filter in repositories, not raw queries.
- **Logging**: emit structured JSON; bind `request_id` and `tenant_id` to the context.
- **Tests**: pytest, in `backend/tests/`. Use `httpx.AsyncClient` against `create_app()`.

## What NOT to do in Sprint 1

- Don't add AI / LLM calls.
- Don't add authentication or authorization.
- Don't add business models beyond a single `Tenant` and `User` placeholder.
- Don't hardcode URLs, secrets, or feature flags.

## Useful commands

```bash
# local
docker compose up --build
docker compose logs -f backend
docker compose exec backend alembic revision --autogenerate -m "msg"
docker compose exec backend pytest
```

## Development Rules

- Never use sys.path modifications.
- Never rely on PYTHONPATH hacks.
- Always use proper Python package imports.
- Ensure every package contains __init__.py where needed.
- Before writing imports, inspect the actual repository structure.
- Generated code must run with:
  uvicorn backend.app.main:app --reload