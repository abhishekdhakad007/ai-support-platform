# Tasks backlog

> AI-agent friendly ledger. Update statuses as work progresses. Each task
> is small enough to be picked up and finished in one sitting.

## Sprint 1 — Foundation ✅

| ID | Task | Status |
|---|---|---|
| S1-01 | Create repo skeleton | ✅ |
| S1-02 | Docker Compose (backend, postgres, redis, qdrant) | ✅ |
| S1-03 | Backend Dockerfile (multi-stage, non-root) | ✅ |
| S1-04 | `pydantic-settings` configuration | ✅ |
| S1-05 | Structured logging (structlog) | ✅ |
| S1-06 | SQLAlchemy 2.0 engine + session | ✅ |
| S1-07 | Alembic wired to `Base.metadata` | ✅ |
| S1-08 | FastAPI app factory + request-id middleware | ✅ |
| S1-09 | `GET /health` (liveness) + `GET /health/ready` (readiness) | ✅ |
| S1-10 | Smoke tests | ✅ |
| S1-11 | Docs: architecture, tasks, ADR-001 | ✅ |

## Sprint 2 — Tenants & Auth

| ID | Task |
|---|---|
| S2-01 | `Tenant` and `User` ORM models + first Alembic migration |
| S2-02 | `current_tenant` `ContextVar` + middleware |
| S2-03 | Tenant-scoped repository base class |
| S2-04 | JWT issuing + validation + `current_user` dependency |
| S2-05 | API key issuance for channel webhooks |
| S2-06 | Password hashing (argon2id) + `POST /auth/register` + `POST /auth/login` |
| S2-07 | Rate limiting middleware (Redis-backed) |

## Sprint 3 — AI & RAG

| ID | Task |
|---|---|
| S3-01 | Anthropic + OpenAI provider clients |
| S3-02 | Model router with fallback |
| S3-03 | Embedder abstraction |
| S3-04 | Qdrant client + collection management |
| S3-05 | Ingestion pipeline (chunk + embed + upsert) |
| S3-06 | Retriever with hybrid (vector + BM25) scoring |

## Sprint 4 — Channels

| ID | Task |
|---|---|
| S4-01 | Channel adapter interface + `InboundMessage` / `OutboundMessage` |
| S4-02 | Telegram adapter (webhook + outbound API) |
| S4-03 | WhatsApp Cloud API adapter |
| S4-04 | Web Chat adapter (WebSocket) |

## Sprint 5 — Analytics & SaaS

| ID | Task |
|---|---|
| S5-01 | Conversation & message analytics |
| S5-02 | Tenant billing (Stripe) |
| S5-03 | Usage quotas + soft/hard limits |
| S5-04 | Admin dashboard API |

## Cross-cutting

| ID | Task | Status |
|---|---|---|
| X-01 | CI: lint (ruff) + type-check (mypy) + tests (pytest) | ⏳ |
| X-02 | Pre-commit hooks | ⏳ |
| X-03 | Observability: OpenTelemetry + Prometheus metrics | ⏳ |
| X-04 | Production Helm chart / Terraform | ⏳ |
