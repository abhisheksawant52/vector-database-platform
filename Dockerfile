# syntax=docker/dockerfile:1

# ---- Builder stage -------------------------------------------------------
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

COPY pyproject.toml README.md ./
COPY src ./src

# Build a wheel so the runtime image stays small and dependency-pinned.
RUN python -m pip install --upgrade pip build \
    && python -m build --wheel --outdir /dist

# ---- Runtime stage -------------------------------------------------------
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Create an unprivileged user to run the service.
RUN groupadd --system app && useradd --system --gid app --home /app app

WORKDIR /app

COPY --from=builder /dist/*.whl /tmp/
# Install with the API extra so the admin/health service is available.
RUN python -m pip install --no-cache-dir /tmp/*.whl "vector-database-platform[api]" \
    && rm -f /tmp/*.whl

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"

# Default to the optional admin/health API. Override the entrypoint to use the
# `vector-platform` CLI instead, e.g. `docker run ... vector-platform health`.
CMD ["uvicorn", "vector_platform.api:app", "--host", "0.0.0.0", "--port", "8000"]
