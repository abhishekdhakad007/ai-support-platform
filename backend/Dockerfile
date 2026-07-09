# =============================================================================
# AI Support Platform — Backend Dockerfile
# Multi-stage build for a small production image.
# =============================================================================

FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# System deps needed to build some wheels (kept minimal).
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.local/bin:${PATH}" \
    APP_HOME=/app

# Create a non-root user for runtime.
RUN groupadd --system app && useradd --system --gid app --home /app app

WORKDIR ${APP_HOME}

# Copy installed packages from the builder stage.
COPY --from=builder /install /usr/local

# Copy application source.
COPY --chown=app:app . ${APP_HOME}

USER app

EXPOSE 8000

# Default healthcheck — the compose file overrides this with a real probe.
HEALTHCHECK --interval=15s --timeout=5s --retries=5 --start-period=20s \
  CMD python -c "import urllib.request,sys; sys.exit(0) if urllib.request.urlopen('http://localhost:8000/health').status==200 else sys.exit(1)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
