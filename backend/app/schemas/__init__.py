"""Pydantic v2 request/response schemas.

Schemas are kept separate from ORM models so the API contract can evolve
without touching the database schema. Never expose a SQLAlchemy model
directly from a route.
"""
