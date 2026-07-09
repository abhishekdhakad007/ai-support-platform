"""Health check endpoints.

Two routes are exposed:

* ``GET /health``        — liveness. Returns 200 if the process is running.
* ``GET /health/ready``  — readiness. Pings every external dependency
  (PostgreSQL, Redis, Qdrant) and reports per-dependency status.

Splitting liveness from readiness is the standard Kubernetes pattern: a
liveness probe should never fail because Postgres is down (that just makes
the kubelet restart the pod); a readiness probe should.
"""
from __future__ import annotations

import time
from typing import Any, Dict

import redis
from fastapi import APIRouter, status
from pydantic import BaseModel
from sqlalchemy import text

from ...core.config import settings
from ...core.logging import get_logger
from ...db.session import engine

log = get_logger(__name__)

router: APIRouter = APIRouter()


class HealthResponse(BaseModel):
    """Schema for the liveness response."""

    status: str
    app: str
    version: str
    env: str


class DependencyStatus(BaseModel):
    """Schema for a single dependency in the readiness response."""

    name: str
    status: str
    detail: str | None = None
    latency_ms: float | None = None


class ReadinessResponse(BaseModel):
    """Schema for the readiness response."""

    status: str
    dependencies: list[DependencyStatus]


def _check_postgres() -> DependencyStatus:
    started = time.perf_counter()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return DependencyStatus(
            name="postgres",
            status="ok",
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except Exception as exc:  # noqa: BLE001 — health checks must swallow
        log.warning("health.postgres_failed", error=str(exc))
        return DependencyStatus(
            name="postgres",
            status="down",
            detail=str(exc),
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )


def _check_redis() -> DependencyStatus:
    started = time.perf_counter()
    try:
        client = redis.Redis.from_url(
            settings.redis_url_resolved, socket_connect_timeout=2
        )
        client.ping()
        return DependencyStatus(
            name="redis",
            status="ok",
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except Exception as exc:  # noqa: BLE001
        log.warning("health.redis_failed", error=str(exc))
        return DependencyStatus(
            name="redis",
            status="down",
            detail=str(exc),
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )


def _check_qdrant() -> DependencyStatus:
    """Probe Qdrant by hitting its ``/healthz`` HTTP endpoint.

    We use ``httpx`` because ``qdrant-client`` requires a connection that
    is overkill for a 200-byte probe and would need DI plumbing later.
    """
    import httpx  # local import keeps top-of-module imports minimal

    started = time.perf_counter()
    try:
        with httpx.Client(timeout=2.0) as client:
            resp = client.get(f"{settings.qdrant_url_resolved}/healthz")
            resp.raise_for_status()
        return DependencyStatus(
            name="qdrant",
            status="ok",
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except Exception as exc:  # noqa: BLE001
        log.warning("health.qdrant_failed", error=str(exc))
        return DependencyStatus(
            name="qdrant",
            status="down",
            detail=str(exc),
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness probe",
)
def liveness() -> HealthResponse:
    """Return 200 as long as the process is up.

    No external calls — liveness probes must be cheap and side-effect free.
    """
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        env=settings.app_env,
    )


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    summary="Readiness probe",
)
def readiness() -> ReadinessResponse:
    """Probe every external dependency.

    Returns 200 with ``status="ok"`` only when all dependencies are healthy.
    """
    checks: list[DependencyStatus] = [
        _check_postgres(),
        _check_redis(),
        _check_qdrant(),
    ]
    all_ok = all(c.status == "ok" for c in checks)
    return ReadinessResponse(
        status="ok" if all_ok else "degraded",
        dependencies=checks,
    )


# Convenience for tests that import the dict view.
def readiness_dict() -> Dict[str, Any]:
    """Return a plain dict representation of the readiness state."""
    payload: ReadinessResponse = readiness()
    return payload.model_dump()
