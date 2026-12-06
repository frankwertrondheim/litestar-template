# syntax=docker/dockerfile:1

########## Build stage: install dependencies into a venv ##########
FROM python:3.13-slim AS build

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src

RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir ".[dev]"

########## Runtime stage ##########
FROM python:3.13-slim AS runtime

# Build metadata surfaced in the OpenAPI docs (Swagger/ReDoc).
# BUILD_TIME is a Unix timestamp; BUILD_SHA is the git commit, if available.
ARG BUILD_TIME
ARG BUILD_SHA=unknown
ENV BUILD_TIME=${BUILD_TIME} \
    BUILD_SHA=${BUILD_SHA}

# curl is used by the container HEALTHCHECK
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root user
RUN groupadd --system app && useradd --system --gid app --home-dir /app app

WORKDIR /app

COPY --from=build /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    # Prefer the bind-mounted source tree over the copy baked into the venv
    # (docker-compose mounts ./src at /app/src for live reload).
    PYTHONPATH="/app/src"

COPY src ./src
COPY tests ./tests
COPY logging.ini alembic.ini ./
COPY migrations ./migrations

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/health || exit 1

CMD ["uvicorn", "litestar_template.app:app", "--host", "0.0.0.0", "--port", "8000"]