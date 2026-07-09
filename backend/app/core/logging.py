"""Structured logging configuration (structlog + stdlib bridge).

JSON output in production / containerised environments, colourised key-value
in local development. The configuration is installed once at process start via
``configure_logging()`` and called from ``create_app()``.

Request-scoped fields (``request_id``, ``tenant_id``) are bound to the context
using ``structlog.contextvars.bind_contextvars`` — see the middleware.
"""
from __future__ import annotations

import logging
import sys
from typing import Any, Dict

import structlog

from .config import settings


def configure_logging() -> None:
    """Configure structlog and the stdlib ``logging`` root logger.

    Idempotent: safe to call multiple times, but only the first call has any
    effect (subsequent calls re-apply the same configuration).
    """
    log_level: int = getattr(logging, settings.log_level, logging.INFO)
    is_json: bool = settings.log_json

    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if is_json:
        # Production: one JSON object per line, ready for log aggregators.
        renderer: Any = structlog.processors.JSONRenderer()
    else:
        # Local dev: colourised key/value on stderr.
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )

    # Bridge stdlib logging (uvicorn, sqlalchemy, alembic, ...) into structlog
    # so we get a single, consistent JSON stream.
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        _StdlibToStructlogFormatter(shared_processors=shared_processors, renderer=renderer)
    )

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(log_level)

    # Tame noisy third-party loggers a touch.
    for noisy in ("uvicorn.access", "sqlalchemy.engine.Engine"):
        logging.getLogger(noisy).setLevel(max(log_level, logging.WARNING))


class _StdlibToStructlogFormatter(logging.Formatter):
    """Format stdlib log records through the same structlog pipeline.

    Keeps uvicorn / SQLAlchemy / Alembic output consistent with the rest of
    the application so the resulting log stream is uniform.
    """

    def __init__(self, shared_processors: list[Any], renderer: Any) -> None:
        super().__init__()
        self._shared_processors = shared_processors
        self._renderer = renderer
        self._logger = structlog.get_logger("stdlib")

    def format(self, record: logging.LogRecord) -> str:  # noqa: D401
        event_dict: Dict[str, Any] = {
            "logger": record.name,
            "event": record.getMessage(),
        }
        # Surface the level so JSON consumers can filter without parsing text.
        event_dict["level"] = record.levelname
        for proc in self._shared_processors:
            event_dict = proc(self._logger, record.levelname, event_dict)
        return self._renderer(None, record.levelname, event_dict)


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Return a bound structlog logger.

    Usage::

        from app.core.logging import get_logger
        log = get_logger(__name__)
        log.info("user.created", user_id=user.id)
    """
    return structlog.get_logger(name)
