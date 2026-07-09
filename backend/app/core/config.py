"""Application settings, fully driven by environment variables.

Uses ``pydantic-settings`` so values are validated at boot — any missing or
malformed value will fail fast with a clear error rather than crashing later
deep inside a request handler.

Never import from this module at import-time of unrelated code: keep access
explicit (``from app.core.config import settings``) so tests can override.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All environment-driven configuration for the backend.

    Group values by concern (app / db / cache / vector) so the same settings
    object can be passed around as a single dependency.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- App ----
    app_name: str = Field(default="AI Support Platform", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_json: bool = Field(default=True, alias="LOG_JSON")

    # ---- PostgreSQL ----
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_user: str = Field(default="aisp", alias="POSTGRES_USER")
    postgres_password: str = Field(default="aisp", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="aisp", alias="POSTGRES_DB")
    database_url: str = Field(default="", alias="DATABASE_URL")

    # ---- Redis ----
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")
    redis_url: str = Field(default="", alias="REDIS_URL")

    # ---- Qdrant ----
    qdrant_host: str = Field(default="localhost", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_grpc_port: int = Field(default=6334, alias="QDRANT_GRPC_PORT")
    qdrant_api_key: str = Field(default="", alias="QDRANT_API_KEY")
    qdrant_url: str = Field(default="", alias="QDRANT_URL")

    # ---- CORS ----
    cors_allow_origins: str = Field(
        default="http://localhost:3000", alias="CORS_ALLOW_ORIGINS"
    )

    # ---- Derived helpers ----

    @field_validator("log_level")
    @classmethod
    def _normalise_log_level(cls, value: str) -> str:
        """Uppercase the log level; reject unknown values early."""
        normalised = value.upper().strip()
        if normalised not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError(f"Invalid LOG_LEVEL: {value}")
        return normalised

    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a list (CSV in env)."""
        return [origin.strip() for origin in self.cors_allow_origins.split(",") if origin.strip()]

    @property
    def database_url_resolved(self) -> str:
        """Resolve the SQLAlchemy URL from individual env vars if not provided."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url_resolved(self) -> str:
        """Resolve the Redis URL from individual env vars if not provided."""
        if self.redis_url:
            return self.redis_url
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def qdrant_url_resolved(self) -> str:
        """Resolve the Qdrant URL from individual env vars if not provided."""
        if self.qdrant_url:
            return self.qdrant_url
        return f"http://{self.qdrant_host}:{self.qdrant_port}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached settings accessor.

    ``lru_cache`` ensures the env is parsed exactly once per process, which
    matters for both performance and consistent behaviour across the app.
    """
    return Settings()


# Public singleton for convenience. Prefer injecting ``get_settings`` in
# FastAPI dependencies to keep tests deterministic.
settings: Settings = get_settings()
