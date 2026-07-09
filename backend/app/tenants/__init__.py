"""Multi-tenant primitives.

Future modules:

* ``context.py``  — ``current_tenant`` ``ContextVar`` + ``TenantContext`` middleware.
* ``repository.py`` — ``TenantScopedSession`` wrapper that auto-filters by tenant.
* ``models.py``   — ``Tenant`` ORM model.

Strategy: **shared schema, ``tenant_id`` column on every business table.**
Chosen for operational simplicity at our scale (one DB, easy backups,
standard Alembic flow). Switch to schema-per-tenant only if a customer
demands strict data isolation beyond what row-level filtering provides.
"""
