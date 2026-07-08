"""Weaviate backend backed by the ``weaviate-client`` v4 SDK.

Install with the ``weaviate`` extra::

    pip install "vector-database-platform[weaviate]"

Note: Weaviate class names are capitalised by convention; collection names are
title-cased before being sent to the server.
"""

from __future__ import annotations

try:  # pragma: no cover - exercised only when the optional dep is installed
    import weaviate
    from weaviate.classes.config import Configure, VectorDistances
except ImportError:  # pragma: no cover
    weaviate = None  # type: ignore[assignment]
    Configure = None  # type: ignore[assignment]
    VectorDistances = None  # type: ignore[assignment]

from vector_platform.base import VectorBackend
from vector_platform.logging_config import get_logger
from vector_platform.models import CollectionSpec, DistanceMetric, QueryResult, VectorRecord

logger = get_logger(__name__)


class WeaviateBackend(VectorBackend):
    """Vector backend using a Weaviate server over HTTP."""

    name = "weaviate"

    def __init__(self, url: str, api_key: str | None = None) -> None:
        """Create the backend.

        Args:
            url: Base URL of the Weaviate instance, e.g. ``http://localhost:8080``.
            api_key: Optional API key for secured deployments.
        """
        self._url = url
        self._api_key = api_key
        self._client = None

    def _metric(self, metric: DistanceMetric):
        """Translate a :class:`DistanceMetric` to a Weaviate distance constant."""
        mapping = {
            DistanceMetric.COSINE: VectorDistances.COSINE,
            DistanceMetric.EUCLIDEAN: VectorDistances.L2_SQUARED,
            DistanceMetric.DOT: VectorDistances.DOT,
        }
        return mapping[metric]

    def _get_client(self):
        """Return a lazily-connected Weaviate client."""
        if weaviate is None:  # pragma: no cover
            raise RuntimeError(
                "weaviate-client is not installed; install the 'weaviate' extra to use it"
            )
        if self._client is None:
            logger.info(
                "connecting to weaviate",
                extra={"backend": self.name, "url": self._url},
            )
            secure = self._url.startswith("https")
            host_port = self._url.split("://", 1)[-1]
            host = host_port.split(":")[0]
            port = int(host_port.rsplit(":", 1)[-1]) if ":" in host_port else 8080
            auth = weaviate.auth.AuthApiKey(self._api_key) if self._api_key else None
            self._client = weaviate.connect_to_custom(
                http_host=host,
                http_port=port,
                http_secure=secure,
                grpc_host=host,
                grpc_port=50051,
                grpc_secure=secure,
                auth_credentials=auth,
            )
        return self._client

    @staticmethod
    def _class_name(name: str) -> str:
        """Weaviate class names must start with an uppercase letter."""
        return name[:1].upper() + name[1:]

    def create_collection(self, spec: CollectionSpec) -> None:
        client = self._get_client()
        client.collections.create(
            name=self._class_name(spec.name),
            vector_index_config=Configure.VectorIndex.hnsw(
                distance_metric=self._metric(spec.metric)
            ),
        )

    def delete_collection(self, name: str) -> None:
        self._get_client().collections.delete(self._class_name(name))

    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        client = self._get_client()
        coll = client.collections.get(self._class_name(collection))
        with coll.batch.dynamic() as batch:
            for record in records:
                batch.add_object(properties=record.metadata, uuid=record.id, vector=record.vector)
        return len(records)

    def query(
        self,
        collection: str,
        vector: list[float],
        top_k: int = 10,
    ) -> list[QueryResult]:
        client = self._get_client()
        coll = client.collections.get(self._class_name(collection))
        response = coll.query.near_vector(
            near_vector=vector, limit=top_k, return_metadata=["distance"]
        )
        results: list[QueryResult] = []
        for obj in response.objects:
            distance = getattr(obj.metadata, "distance", 0.0) or 0.0
            results.append(
                QueryResult(id=str(obj.uuid), score=float(distance), metadata=obj.properties or {})
            )
        return results

    def delete(self, collection: str, ids: list[str]) -> int:
        client = self._get_client()
        coll = client.collections.get(self._class_name(collection))
        for identifier in ids:
            coll.data.delete_by_id(identifier)
        return len(ids)

    def health(self) -> bool:
        try:
            return bool(self._get_client().is_ready())
        except Exception:  # pragma: no cover - depends on a live server
            logger.warning("weaviate health check failed", extra={"backend": self.name})
            return False
