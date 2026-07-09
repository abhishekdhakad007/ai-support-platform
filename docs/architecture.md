# Architecture (Sprint 1)

Concise reference for AI agents. Updated as the system grows.

## Bird's-eye view

```
┌──────────────────────────────────────────────────────────────────────┐
│                         Docker Compose (local)                       │
│                                                                      │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────────────┐   │
│   │   backend    │    │   postgres   │    │  qdrant              │   │
│   │  FastAPI     │◄──►│  16-alpine   │    │  v1.12 (vectors)     │   │
│   │  :8000       │    │  :5432       │    │  :6333 / :6334       │   │
│   └──────┬───────┘    └──────────────┘    └──────────────────────┘   │
│          │                                                           │
│          │            ┌──────────────┐                               │
│          └──────────► │   redis      │                               │
│                      │  7-alpine    │                               │
│                      │  :6379       │                               │
│                      └──────────────┘                               │
└──────────────────────────────────────────────────────────────────────┘
```

All four services share a private bridge network (`aisp_net`). Volumes are
named so they survive `docker compose down`.

## Backend module map

```
app/
├── main.py             ← create_app() factory, lifespan, request-id middleware
├── api/v1/             ← HTTP routes (v1)
│   ├── router.py       ← aggregator
│   └── health.py       ← liveness + readiness
├── core/               ← foundation, no feature imports allowed
│   ├── config.py       ← pydantic-settings, all env vars
│   └── logging.py      ← structlog, JSON in prod
├── db/
│   ├── base.py         ← Declarative Base + TimestampMixin
│   └── session.py      ← engine, SessionLocal, get_db()
├── models/             ← SQLAlchemy ORM (Sprint 2+)
├── schemas/            ← Pydantic v2 IO (Sprint 2+)
├── services/           ← Use-case orchestration (Sprint 2+)
├── ai/                 ← LLM provider abstraction (Sprint 3+)
├── rag/                ← Retrieval pipeline, Qdrant (Sprint 3+)
├── auth/               ← JWT, API keys, password hashing (Sprint 2)
├── tenants/            ← Multi-tenant context, tenant-scoped queries (Sprint 2)
└── channels/           ← Telegram / WhatsApp / Web adapters (Sprint 4+)
```

## Request lifecycle

1. Inbound HTTP request hits Uvicorn.
2. CORS middleware evaluates origin.
3. **Request context middleware** assigns / reads `X-Request-ID`, binds it
   (and method + path) to structlog's context vars, starts a timer.
4. Route handler runs; any `Depends(get_db)` yields a SQLAlchemy session.
5. Middleware logs `request.completed` with `status_code` + `elapsed_ms`
   and returns the response with the `X-Request-ID` header.

## Configuration

Every runtime knob lives in `app/core/config.py` as a `Settings` class.
Values are loaded once (`@lru_cache`) from the `backend/.env` file and the
process environment. There is **no fallback to hardcoded values** beyond
local-dev defaults that are safe to ship.

## Logging

* `LOG_JSON=true` (default) → one JSON object per line on stdout.
* `LOG_JSON=false` → colourised key/value pairs (dev ergonomics).
* Stdlib loggers (uvicorn, sqlalchemy) are bridged through structlog so
  every line uses the same shape.
* `request_id`, `tenant_id`, `method`, `path` are bound to the context
  per request.

## Database

* SQLAlchemy 2.0 (typed `Mapped[...]` style).
* Engine is a single module-level object (one pool per process).
* `pool_pre_ping=True` for resilience against dropped connections.
* Sessions are request-scoped via `get_db()`; tests can build their own.
* Naming convention is fixed in `Base.metadata` so Alembic renames are
  stable across refactors.

## Migrations

* Alembic `script_location = backend/alembic`.
* `alembic/env.py` imports `Base.metadata` directly — `--autogenerate`
  sees every model the moment it's defined in `app/models/`.
* URL is taken from `Settings` (env wins over `alembic.ini`).

## Multi-tenancy (planned)

* Strategy: shared schema + `tenant_id` column on every business table.
* Tenant context is exposed as a `ContextVar` (`app.tenants.context`).
* A repository helper auto-filters by `tenant_id` to prevent leaks.
* Qdrant collections are namespaced per tenant (`{tenant_id}_{collection}`).

## What's explicitly NOT in Sprint 1

* No AI / LLM calls.
* No auth (no JWT, no API keys, no passwords).
* No business models beyond what migrations produce on the first run
  (none — the first migration is added in Sprint 2 with `Tenant` and `User`).
* No channel webhooks.

See [tasks.md](tasks.md) for the ordered backlog and
[decisions/ADR-001-project-foundation.md](decisions/ADR-001-project-foundation.md)
for the rationale of these choices.
