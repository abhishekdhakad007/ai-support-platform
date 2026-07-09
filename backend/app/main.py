"""FastAPI application entrypoint.

The ``create_app`` factory builds and configures the application. Run with::

    uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import asyncio
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncIterator

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.v1.router import api_router
from .core.config import settings
from .core.logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Application lifespan.

    Configure logging on startup and emit a single "started" event so the
    deployment platform can confirm the process is ready. There is nothing
    to release on shutdown in Sprint 1.
    """
    configure_logging()
    log = get_logger("app.lifespan")
    log.info(
        "app.started",
        app=settings.app_name,
        env=settings.app_env,
        version=settings.app_version,
    )
    try:
        yield
    except asyncio.CancelledError:
        log.info("app.shutdown", app=settings.app_name, reason="cancelled")
    finally:
        log.info("app.stopped", app=settings.app_name)


def create_app() -> FastAPI:
    """Build a fully configured FastAPI instance.

    Kept as a factory so tests can create isolated apps with overridden
    settings / routers.
    """
    configure_logging()
    log = get_logger("app.factory")

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.app_debug,
        lifespan=lifespan,
        docs_url="/docs" if settings.app_debug else None,
        redoc_url="/redoc" if settings.app_debug else None,
        openapi_url="/openapi.json" if settings.app_debug else None,
    )

    # CORS — origins from settings; tighten this in production.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    async def root() -> dict[str, str]:
        """Return a lightweight service description at the API root."""
        return {
            "status": "ok",
            "service": settings.app_name,
            "version": settings.app_version,
        }

    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        """Bind a request id + structured fields to the logging context.

        Every log line emitted while handling a request is enriched with
        ``request_id`` (UUID4) and the HTTP method + path, which makes
        tracing a request across services trivial.
        """
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:  # noqa: BLE001
            log.exception("request.unhandled_error", error=str(exc))
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        log.info(
            "request.completed",
            status_code=response.status_code,
            elapsed_ms=elapsed_ms,
        )
        return response

    app.include_router(api_router, prefix="/api/v1")

    return app


app: FastAPI = create_app()
