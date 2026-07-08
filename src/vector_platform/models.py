"""Typed data models shared across all vector store backends.

These pydantic models form the stable public contract of the client library:
callers construct :class:`VectorRecord` / :class:`CollectionSpec` objects and
receive :class:`QueryResult` objects regardless of which backend is active.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class DistanceMetric(str, Enum):
    """Similarity/distance metric used when comparing vectors."""

    COSINE = "cosine"
    EUCLIDEAN = "euclidean"
    DOT = "dot"


class VectorRecord(BaseModel):
    """A single vector plus its identity and metadata.

    Attributes:
        id: Stable, unique identifier for the record within a collection.
        vector: Dense embedding as a list of floats.
        metadata: Arbitrary JSON-serialisable payload stored alongside the vector.
    """

    id: str
    vector: list[float]
    metadata: dict = Field(default_factory=dict)

    @field_validator("vector")
    @classmethod
    def _non_empty_vector(cls, value: list[float]) -> list[float]:
        if not value:
            raise ValueError("vector must contain at least one dimension")
        return value


class CollectionSpec(BaseModel):
    """Definition of a collection/table to create in a backend.

    Attributes:
        name: Collection (Qdrant/Weaviate) or table (pgvector) name.
        dimension: Number of dimensions each stored vector must have.
        metric: Distance metric used for similarity search.
    """

    name: str
    dimension: int = Field(gt=0)
    metric: DistanceMetric = DistanceMetric.COSINE


class QueryResult(BaseModel):
    """A single scored hit returned from a similarity query.

    Attributes:
        id: Identifier of the matched record.
        score: Similarity/distance score as reported by the backend.
        metadata: Metadata payload of the matched record.
    """

    id: str
    score: float
    metadata: dict = Field(default_factory=dict)
