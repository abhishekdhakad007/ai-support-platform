"""SQLAlchemy engine, session factory, and FastAPI session dependency.

The engine is created once at module import. ``SessionLocal`` is the factory
used by repositories and tests. ``get_db`` is a dependency that yields a
session per request and always closes it (even on exceptions).
"""
from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from ..core.config import settings


def _build_engine() -> Engine:
    """Build the SQLAlchemy engine with sensible production defaults."""
    return create_engine(
        settings.database_url_resolved,
        pool_pre_ping=True,  # detect dropped connections before use
        pool_size=5,
        max_overflow=10,
        future=True,
    )


engine: Engine = _build_engine()

SessionLocal: sessionmaker[Session] = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,  # keep ORM attrs usable after commit
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a session and guarantees cleanup.

    Usage::

        @router.get("/items")
        def list_items(db: Session = Depends(get_db)) -> ...:
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
