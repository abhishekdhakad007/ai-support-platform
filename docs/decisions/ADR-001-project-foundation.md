# ADR-001 — Project foundation (Sprint 1)

- **Status:** Accepted
- **Date:** 2026-07-09
- **Sprint:** 1
- **Deciders:** Platform team

## Context

The AI Support Platform needs a foundation that future sprints (auth,
tenants, AI, channels) can build on without rewrites. The first sprint
must produce a runnable application stack (FastAPI + Postgres + Redis +
Qdrant) with no business logic, and must set conventions the team will
follow for the lifetime of the project.

## Decision

### 1. Web framework: FastAPI on Uvicorn

FastAPI gives us typed request/response models (Pydantic v2), OpenAPI for
free, and an async-friendly ecosystem. Uvicorn is the standard ASGI
server and supports HTTP/1.1 + websockets — both will be needed for the
web-chat channel.

### 2. Settings: pydantic-settings v2

All configuration comes from environment variables. Pydantic-settings
validates types and required values at boot, failing fast if a key is
missing or malformed. Defaults are safe-for-dev; production deploys must
override.

### 3. Logging: structlog

JSON-structured logs are the contract with log aggregators. structlog
gives us:

* one line per record, parseable without regex;
* context-bound fields (`request_id`, `tenant_id`);
* a stdlib bridge so uvicorn / SQLAlchemy / Alembic all flow through the
  same renderer.

### 4. Database: SQLAlchemy 2.0 + Alembic

SQLAlchemy 2.0's typed `Mapped[...]` API catches a whole class of mistakes
at type-check time. Alembic is the de-facto migration tool, and wiring
`env.py` to `Base.metadata` makes `--autogenerate` work the moment a
model is added.

### 5. PostgreSQL driver: psycopg 3 (binary)

Officially the recommended driver in SQLAlchemy 2.0 docs. Native async
support, modern typing, no `libpq` system dependency when using
`psycopg[binary]`.

### 6. Multi-tenancy: shared schema with `tenant_id` column

We are betting on operational simplicity for our scale: one database,
straightforward Alembic flow, easy backups. The cost is that every
repository must filter by `tenant_id` — mitigated by a
`TenantScopedSession` helper. If a customer ever needs hard isolation, we
can revisit schema-per-tenant.

### 7. Application shape: `create_app()` factory

Tests need isolated FastAPI instances with overridden dependencies. A
global `app = FastAPI()` blocks that. The factory also gives us a single
place to register middleware, exception handlers, and routers.

### 8. Health checks: liveness + readiness (split)

Liveness: process up (no external calls). Readiness: every dependency
reachable. Standard Kubernetes pattern — never let a flaky Postgres
trigger a pod restart.

### 9. Project layout: feature-based packages

`auth/`, `ai/`, `rag/`, `tenants/`, `channels/`, `services/`, `models/`,
`schemas/` — each package is small, focused, and import-clean (no
cycles). `core/` is the foundation layer and must not import from
feature packages.

### 10. Container build: multi-stage, non-root

Builder stage compiles wheels; runtime stage copies the install prefix and
runs as a non-root `app` user. Smaller image, fewer attack surfaces.

## Consequences

* All future modules must respect the import rules in §9.
* Any new dependency must be justified in a follow-up ADR.
* Tests that touch the database need a Testcontainer / pytest-postgres
  fixture; we accept this cost in Sprint 2.

## Alternatives considered

* **Django** — heavier than we need; built-in ORM and admin are not
  load-bearing for us.
* **Flask** — no first-class async, no Pydantic integration, no OpenAPI
  out of the box.
* **SQLModel** — appealing but it adds another abstraction on top of
  SQLAlchemy 2.0 and limits Alembic's visibility into the schema.
* **Schema-per-tenant** — premature; can be added later if a real
  customer demands it.
* **Sync SQLAlchemy** — chosen for Sprint 1 for simplicity. Async is a
  per-route decision in FastAPI; we will opt in only where it pays off
  (AI streaming, long-polling channels).
