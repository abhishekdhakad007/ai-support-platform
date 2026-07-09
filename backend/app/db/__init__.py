"""Database package: SQLAlchemy engine, session factory, and declarative Base.

* ``base``    — ``Base`` class all ORM models inherit from.
* ``session`` — ``engine``, ``SessionLocal``, and the ``get_db`` dependency.

The Base is the source of truth for Alembic: ``autogenerate`` reads
``Base.metadata`` to compare the model definitions to the live database.
"""
