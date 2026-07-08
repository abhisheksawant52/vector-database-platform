"""Smoke tests: the package and its public surface import cleanly."""

from __future__ import annotations

import vector_platform


def test_version() -> None:
    assert vector_platform.__version__ == "0.1.0"


def test_public_exports() -> None:
    assert hasattr(vector_platform, "VectorClient")
    assert hasattr(vector_platform, "get_backend")
