"""Optional FastAPI admin/health API for the vector platform.

This is a small, optional surface for operators — it is not the primary
interface (the library and CLI are). Install with the ``api`` extra::

    pip install "vector-database-platform[api]"
    uvicorn vector_platform.api:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from vector_platform import __version__
from vector_platform.client import VectorClient


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    app = FastAPI(title="Vector Database Platform Admin API", version=__version__)
    client = VectorClient()

    @app.get("/health")
    def health() -> dict:
        """Liveness probe — always returns ok if the process is up."""
        return {"status": "ok", "backend": client.backend.name, "version": __version__}

    @app.get("/ready")
    def ready() -> JSONResponse:
        """Readiness probe — verifies the active backend is reachable."""
        ok = client.health()
        status = 200 if ok else 503
        return JSONResponse(
            status_code=status,
            content={"status": "ready" if ok else "unavailable", "backend": client.backend.name},
        )

    return app


app = create_app()
