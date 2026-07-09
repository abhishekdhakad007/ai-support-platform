"""Core package: configuration, logging, application factory primitives.

This package is the foundation of the application. It contains:

* ``config``     — environment-driven settings (pydantic-settings).
* ``logging``    — structured logging configuration (structlog).

No business logic should live here. Other modules import from ``core`` but
``core`` must never import from feature packages (avoids cycles).
"""
