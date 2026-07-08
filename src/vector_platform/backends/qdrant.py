"""Qdrant backend backed by the official ``qdrant-client`` SDK.

Install with the ``qdrant`` extra::

    pip install "vector-database-platform[qdrant]"
"""

from __future__ import annotations

try:  # pragma: no cover - exercised only when the optional dep is installed
    from qdrant_client import QdrantClient
    from qdrant_client import models as qmodels
except ImportError:  # pragma: no cover
    QdrantClient = None  # type: ignore[assignment,misc]
    qmodels = None  # type: ignore[assignment]

from vector_platform.base import VectorBackend
from vector_platform.logging_config import get_logger
from vector_platform.models import CollectionSpec, DistanceMetric, QueryResult, VectorRecord

logger = get_logger(__name__)

_METRIC_MAP = {
    DistanceMetric.COSINE: "Cosine",
    DistanceMetric.EUCLIDEAN: "Euclid",
    DistanceMetric.DOT: "Dot",
}


class QdrantBackend(VectorBackend):
    """Vector backend using a Qdrant server over HTTP/gRPC."""

    name = "qdrant"

    def __init__(self, url: str, api_key: str | None = None) -> None:
        """Create the backend.

        Args:
            url: Base URL of the Qdrant instance, e.g. ``http://localhost:6333``.
            api_key: Optional API key for secured deployments.
        """
        self._url = url
        self._api_key = api_key
        self._client: "QdrantClient | None" = None

    def _get_client(self) -> "QdrantClient":
        """Return a lazily-initialised Qdrant client."""
        if QdrantClient is None:  # pragma: no cover
            raise RuntimeError(
                "qdrant-client is not installed; install the 'qdrant' extra to use this backend"
            )
        if self._client is None:
            logger.info("connecting to qdrant", extra={"backend": self.name, "url": self._url})
            self._client = QdrantClient(url=self._url, api_key=self._api_key)
        return self._client

    def create_collection(self, spec: CollectionSpec) -> None:
        client = self._get_client()
        distance = getattr(qmodels.Distance, _METRIC_MAP[spec.metric].upper())
        client.recreate_collection(
            collection_name=spec.name,
            vectors_config=qmodels.VectorParams(size=spec.dimension, distance=distance),
        )

    def delete_collection(self, name: str) -> None:
        self._get_client().delete_collection(collection_name=name)

    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        client = self._get_client()
        points = [
            qmodels.PointStruct(id=r.id, vector=r.vector, payload=r.metadata) for r in records
        ]
        client.upsert(collection_name=collection, points=points)
        return len(records)

    def query(
        self,
        collection: str,
        vector: list[float],
        top_k: int = 10,
    ) -> list[QueryResult]:
        client = self._get_client()
        hits = client.search(collection_name=collection, query_vector=vector, limit=top_k)
        return [
            QueryResult(id=str(hit.id), score=float(hit.score), metadata=hit.payload or {})
            for hit in hits
        ]

    def delete(self, collection: str, ids: list[str]) -> int:
        client = self._get_client()
        client.delete(
            collection_name=collection,
            points_selector=qmodels.PointIdsList(points=list(ids)),
        )
        return len(ids)

    def health(self) -> bool:
        try:
            self._get_client().get_collections()
            return True
        except Exception:  # pragma: no cover - depends on a live server
            logger.warning("qdrant health check failed", extra={"backend": self.name})
            return False
