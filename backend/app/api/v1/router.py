"""v1 API aggregator.

Routers from individual feature modules are included here. The aggregator
itself is mounted under ``/api/v1`` by ``app.main:create_app``.
"""
from __future__ import annotations

from fastapi import APIRouter

from . import health

api_router: APIRouter = APIRouter()
api_router.include_router(health.router, tags=["health"])
