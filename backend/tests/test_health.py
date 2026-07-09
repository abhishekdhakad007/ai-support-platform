"""Smoke tests: the application builds and the liveness route returns 200.

These tests intentionally avoid network calls (DB / Redis / Qdrant) so they
can run anywhere — including CI containers that have no access to the
local docker-compose stack. ``/health/ready`` is covered separately once a
test database is wired up.
"""
from __future__ import annotations

import asyncio
import importlib

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import create_app, lifespan


def test_create_app_returns_fastapi_instance() -> None:
    """The factory must produce a FastAPI app."""
    app = create_app()
    assert app.title  # non-empty


def test_liveness_endpoint_returns_ok() -> None:
    """``GET /api/v1/health`` should always return 200 + status=ok."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "app" in body and "version" in body and "env" in body


def test_root_endpoint_returns_service_info() -> None:
    """``GET /`` should return a small JSON payload for the API root."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "AI Support Platform"


def test_backend_package_imports_work() -> None:
    """The app should load when imported through the ``backend.app`` package path."""
    module = importlib.import_module("backend.app.main")
    assert callable(module.create_app)


@pytest.mark.asyncio
async def test_lifespan_handles_shutdown_cancellation() -> None:
    """The lifespan manager should stop cleanly when shutdown is cancelled."""
    async with lifespan(FastAPI()):
        raise asyncio.CancelledError


def test_request_id_header_is_echoed() -> None:
    """The middleware should attach a ``X-Request-ID`` header to every response."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health", headers={"X-Request-ID": "abc-123"})
    assert response.headers.get("X-Request-ID") == "abc-123"
