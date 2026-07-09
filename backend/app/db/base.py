"""Declarative Base for all SQLAlchemy ORM models.

Importing this module also imports the ``models`` package so that every
model registers its table on ``Base.metadata`` — required for Alembic
autogeneration to see them.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Naming conventions keep Alembic-generated constraints stable across
# refactors. Without this, every autogenerate would rename things.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base class.

    Custom ``__init_subclass__`` adds ``created_at`` / ``updated_at`` columns
    to any model that wants them, but is opt-in (see ``TimestampedMixin``).
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class TimestampMixin:
    """Mixin adding ``created_at`` and ``updated_at`` columns to a model.

    The values are populated by SQLAlchemy ``default``/``onupdate`` so they
    are always written by the database, not the application.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default="now()",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default="now()",
        onupdate="now()",
    )


__all__: list[str] = ["Base", "TimestampMixin"]


def _import_models() -> None:
    """Import all model modules so they register on ``Base.metadata``."""
    # Imported lazily to avoid a circular import at module load time.
    from app import models  # noqa: F401  (import for side effects)


_import_models()
