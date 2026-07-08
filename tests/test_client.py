"""Tests for the VectorClient facade and the get_backend factory.

These tests use an in-memory fake backend so they never touch a real vector
store, exercising the facade delegation and the factory's backend selection.
"""

from __future__ import annotations

import pytest

from vector_platform.base import VectorBackend
from vector_platform.client import VectorClient, get_backend
from vector_platform.config import BackendName, Settings
from vector_platform.models import CollectionSpec, QueryResult, VectorRecord


class FakeBackend(VectorBackend):
    """A minimal in-memory backend for tests."""

    name = "fake"

    def __init__(self) -> None:
        self.store: dict[str, dict[str, VectorRecord]] = {}

    def create_collection(self, spec: CollectionSpec) -> None:
        self.store.setdefault(spec.name, {})

    def delete_collection(self, name: str) -> None:
        self.store.pop(name, None)

    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        bucket = self.store.setdefault(collection, {})
        for record in records:
            bucket[record.id] = record
        return len(records)

    def query(self, collection: str, vector: list[float], top_k: int = 10) -> list[QueryResult]:
        bucket = self.store.get(collection, {})
        return [QueryResult(id=r.id, score=1.0, metadata=r.metadata) for r in bucket.values()][
            :top_k
        ]

    def delete(self, collection: str, ids: list[str]) -> int:
        bucket = self.store.get(collection, {})
        removed = 0
        for identifier in ids:
            if bucket.pop(identifier, None) is not None:
                removed += 1
        return removed

    def health(self) -> bool:
        return True


def test_client_delegates_to_backend() -> None:
    client = VectorClient(backend=FakeBackend())
    client.create_collection(CollectionSpec(name="docs", dimension=3))
    assert client.upsert("docs", [VectorRecord(id="a", vector=[0.1, 0.2, 0.3])]) == 1
    results = client.query("docs", [0.1, 0.2, 0.3], top_k=5)
    assert results[0].id == "a"
    assert client.delete("docs", ["a"]) == 1
    assert client.health() is True


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        (BackendName.PGVECTOR, "pgvector"),
        (BackendName.QDRANT, "qdrant"),
        (BackendName.WEAVIATE, "weaviate"),
        ("pgvector", "pgvector"),
    ],
)
def test_get_backend_selects_by_name(name: str | BackendName, expected: str) -> None:
    backend = get_backend(name, settings=Settings())
    assert backend.name == expected


def test_get_backend_rejects_unknown() -> None:
    with pytest.raises(ValueError):
        get_backend("cassandra", settings=Settings())
