"""Tests for the shared pydantic models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from vector_platform.models import CollectionSpec, DistanceMetric, QueryResult, VectorRecord


def test_vector_record_defaults_metadata() -> None:
    record = VectorRecord(id="a", vector=[0.1, 0.2, 0.3])
    assert record.metadata == {}
    assert record.vector == [0.1, 0.2, 0.3]


def test_vector_record_rejects_empty_vector() -> None:
    with pytest.raises(ValidationError):
        VectorRecord(id="a", vector=[])


def test_collection_spec_requires_positive_dimension() -> None:
    with pytest.raises(ValidationError):
        CollectionSpec(name="docs", dimension=0)


def test_collection_spec_defaults_to_cosine() -> None:
    spec = CollectionSpec(name="docs", dimension=8)
    assert spec.metric is DistanceMetric.COSINE


def test_query_result_roundtrip() -> None:
    result = QueryResult(id="a", score=0.42, metadata={"k": "v"})
    assert result.model_dump() == {"id": "a", "score": 0.42, "metadata": {"k": "v"}}
