"""vector_platform — a unified Python client across pgvector, Qdrant, and Weaviate.

This package exposes a single :class:`VectorClient` facade with a consistent
interface (``create_collection``, ``upsert``, ``query``, ``delete``, ``health``)
that delegates to a configurable backend. The concrete backend is selected at
runtime via :func:`get_backend` and the :class:`~vector_platform.config.Settings`
configuration object.
"""

from __future__ import annotations

from vector_platform.client import VectorClient, get_backend

__version__ = "0.1.0"

__all__ = ["VectorClient", "get_backend", "__version__"]
