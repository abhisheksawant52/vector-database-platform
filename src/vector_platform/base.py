"""Abstract base class defining the unified vector backend contract.

Every concrete backend (pgvector, Qdrant, Weaviate) implements
:class:`VectorBackend`. The facade :class:`~vector_platform.client.VectorClient`
depends only on this interface, which is what makes the backends
interchangeable.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from vector_platform.models import CollectionSpec, QueryResult, VectorRecord


class VectorBackend(ABC):
    """Interface every vector store backend must implement.

    Implementations are expected to be cheap to construct (connections may be
    established lazily) and to translate the shared :mod:`vector_platform.models`
    types to and from their native client representations.
    """

    name: str = "base"

    @abstractmethod
    def create_collection(self, spec: CollectionSpec) -> None:
        """Create a collection/table described by ``spec``.

        Implementations should be idempotent where the backend allows it
        (``CREATE ... IF NOT EXISTS`` semantics).

        Args:
            spec: The collection name, dimension, and distance metric.
        """
        raise NotImplementedError

    @abstractmethod
    def delete_collection(self, name: str) -> None:
        """Delete a collection/table and all of its vectors.

        Args:
            name: Name of the collection/table to drop.
        """
        raise NotImplementedError

    @abstractmethod
    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        """Insert or update vectors in a collection.

        Args:
            collection: Target collection/table name.
            records: Vectors to write.

        Returns:
            The number of records written.
        """
        raise NotImplementedError

    @abstractmethod
    def query(
        self,
        collection: str,
        vector: list[float],
        top_k: int = 10,
    ) -> list[QueryResult]:
        """Return the ``top_k`` nearest neighbours to ``vector``.

        Args:
            collection: Collection/table to search.
            vector: Query embedding.
            top_k: Maximum number of results to return.

        Returns:
            Scored results ordered from most to least similar.
        """
        raise NotImplementedError

    @abstractmethod
    def delete(self, collection: str, ids: list[str]) -> int:
        """Delete vectors by identifier.

        Args:
            collection: Collection/table to delete from.
            ids: Identifiers of the records to remove.

        Returns:
            The number of records deleted.
        """
        raise NotImplementedError

    @abstractmethod
    def health(self) -> bool:
        """Return ``True`` if the backend is reachable and ready to serve."""
        raise NotImplementedError
