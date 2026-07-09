"""ORM models.

Every model inherits from ``app.db.base.Base``. The base import in
``app.db.base`` registers all models on ``Base.metadata`` for Alembic
autogeneration, so adding a new model only requires:

1. Defining it here.
2. Running ``alembic revision --autogenerate -m "..."``.

Conventions:

* Use ``Mapped[...]`` annotations (SQLAlchemy 2.0 style).
* Use ``TimestampMixin`` for ``created_at`` / ``updated_at``.
* Use ``UUID`` primary keys (not auto-increment ints) to support
  multi-region replicas and safer client-side IDs.
* Every business table carries ``tenant_id`` (multi-tenancy is global).
"""
