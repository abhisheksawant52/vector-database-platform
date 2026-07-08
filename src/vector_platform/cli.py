"""Command-line interface for the vector platform client.

Exposes ``vector-platform`` with subcommands to create collections, upsert
vectors from a JSON file, run similarity queries, and check backend health.
The active backend is chosen via the ``VECTOR_BACKEND`` environment variable
(see ``.env.example``).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from vector_platform.client import VectorClient
from vector_platform.config import get_settings
from vector_platform.models import CollectionSpec, DistanceMetric, VectorRecord


@click.group()
@click.version_option(package_name="vector-database-platform")
def main() -> None:
    """Unified CLI for pgvector, Qdrant, and Weaviate vector stores."""


@main.command("create-collection")
@click.argument("name")
@click.option("--dimension", "-d", type=int, default=None, help="Vector dimension.")
@click.option(
    "--metric",
    "-m",
    type=click.Choice([m.value for m in DistanceMetric]),
    default=DistanceMetric.COSINE.value,
    help="Distance metric.",
)
def create_collection(name: str, dimension: int | None, metric: str) -> None:
    """Create collection NAME in the active backend."""
    settings = get_settings()
    spec = CollectionSpec(
        name=name,
        dimension=dimension or settings.default_dimension,
        metric=DistanceMetric(metric),
    )
    VectorClient(settings=settings).create_collection(spec)
    click.echo(f"created collection '{name}' (dim={spec.dimension}, metric={spec.metric.value})")


@main.command("upsert")
@click.argument("collection")
@click.argument("json_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def upsert(collection: str, json_file: Path) -> None:
    """Upsert records into COLLECTION from a JSON_FILE.

    The file must contain a JSON array of objects with ``id``, ``vector`` and
    optional ``metadata`` keys.
    """
    raw = json.loads(json_file.read_text(encoding="utf-8"))
    records = [VectorRecord(**item) for item in raw]
    count = VectorClient().upsert(collection, records)
    click.echo(f"upserted {count} record(s) into '{collection}'")


@main.command("query")
@click.argument("collection")
@click.option("--vector", "-v", "vector_file", type=click.Path(exists=True, path_type=Path))
@click.option("--top-k", "-k", type=int, default=10, help="Number of results.")
def query(collection: str, vector_file: Path | None, top_k: int) -> None:
    """Query COLLECTION with a vector read from a JSON file (array of floats)."""
    if vector_file is None:
        raise click.UsageError("--vector JSON file is required")
    vector = json.loads(vector_file.read_text(encoding="utf-8"))
    results = VectorClient().query(collection, vector, top_k=top_k)
    click.echo(json.dumps([r.model_dump() for r in results], indent=2))


@main.command("health")
def health() -> None:
    """Check whether the active backend is reachable."""
    client = VectorClient()
    ok = client.health()
    click.echo(f"backend={client.backend.name} healthy={ok}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":  # pragma: no cover
    main()
