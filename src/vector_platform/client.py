"""Unified client facade and backend factory.

:class:`VectorClient` is the single entry point applications use. It resolves a
concrete :class:`~vector_platform.base.VectorBackend` via :func:`get_backend`
and forwards the unified operations to it.
"""

from __future__ import annotations

from vector_platform.base import VectorBackend
from vector_platform.config import BackendName, Settings, get_settings
from vector_platform.logging_config import configure_logging, get_logger
from vector_platform.models import CollectionSpec, QueryResult, VectorRecord

logger = get_logger(__name__)


def get_backend(name: str | BackendName, settings: Settings | None = None) -> VectorBackend:
    """Construct the concrete backend selected by ``name``.

    Args:
        name: Backend identifier (``pgvector``, ``qdrant``, or ``weaviate``).
        settings: Optional settings override; defaults to environment settings.

    Returns:
        A ready-to-use (but not yet connected) backend instance.

    Raises:
        ValueError: If ``name`` is not a supported backend.
    """
    settings = settings or get_settings()
    backend = BackendName(name)

    if backend is BackendName.PGVECTOR:
        from vector_platform.backends.pgvector import PgVectorBackend

        return PgVectorBackend(dsn=settings.pgvector_dsn, dimension=settings.default_dimension)

    if backend is BackendName.QDRANT:
        from vector_platform.backends.qdrant import QdrantBackend

        return QdrantBackend(url=settings.qdrant_url, api_key=settings.qdrant_api_key)

    if backend is BackendName.WEAVIATE:
        from vector_platform.backends.weaviate import WeaviateBackend

        return WeaviateBackend(url=settings.weaviate_url, api_key=settings.weaviate_api_key)

    raise ValueError(f"unsupported backend: {name}")  # pragma: no cover


class VectorClient:
    """A backend-agnostic vector store client.

    Example:
        >>> client = VectorClient()  # backend chosen from VECTOR_BACKEND
        >>> client.create_collection(CollectionSpec(name="docs", dimension=1536))
        >>> client.upsert("docs", [VectorRecord(id="a", vector=[0.1] * 1536)])
        >>> client.query("docs", [0.1] * 1536, top_k=5)
    """

    def __init__(
        self,
        backend: VectorBackend | None = None,
        settings: Settings | None = None,
    ) -> None:
        """Create the client.

        Args:
            backend: Explicit backend to use; if omitted one is built from settings.
            settings: Configuration override; defaults to environment settings.
        """
        self.settings = settings or get_settings()
        configure_logging(self.settings.log_level)
        self.backend = backend or get_backend(self.settings.backend, self.settings)
        logger.info("vector client ready", extra={"backend": self.backend.name})

    def create_collection(self, spec: CollectionSpec) -> None:
        """Create a collection/table. See :meth:`VectorBackend.create_collection`."""
        self.backend.create_collection(spec)

    def delete_collection(self, name: str) -> None:
        """Delete a collection/table. See :meth:`VectorBackend.delete_collection`."""
        self.backend.delete_collection(name)

    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        """Insert or update vectors. See :meth:`VectorBackend.upsert`."""
        return self.backend.upsert(collection, records)

    def query(
        self,
        collection: str,
        vector: list[float],
        top_k: int = 10,
    ) -> list[QueryResult]:
        """Run a similarity query. See :meth:`VectorBackend.query`."""
        return self.backend.query(collection, vector, top_k)

    def delete(self, collection: str, ids: list[str]) -> int:
        """Delete vectors by id. See :meth:`VectorBackend.delete`."""
        return self.backend.delete(collection, ids)

    def health(self) -> bool:
        """Return whether the active backend is reachable."""
        return self.backend.health()
