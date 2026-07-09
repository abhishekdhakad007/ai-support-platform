# AI Support Platform

Production-grade, multi-tenant AI Support Platform — Telegram, WhatsApp, Web Chat, RAG, AI Agents, analytics, SaaS.

> **Status:** Sprint 1 — Foundation only. No AI, auth, or business logic yet.

## Stack

Python 3.12 · FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL · Redis · Qdrant · Docker · Pydantic v2

## Quick start

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

### Run the backend locally

From the project root, start the FastAPI app with:

```bash
.\.venv\Scripts\python -m uvicorn backend.app.main:app --reload
```

The app is imported through the package path `backend.app.main`, so this is the supported local startup command for Sprint 1.

## Documentation

- [Architecture](docs/architecture.md)
- [Tasks backlog](docs/tasks.md)
- [Decisions (ADRs)](docs/decisions/)

## Layout

```
ai-support-platform/
├── backend/   # FastAPI app
├── docs/      # Architecture, tasks, ADRs
└── docker-compose.yml
```
