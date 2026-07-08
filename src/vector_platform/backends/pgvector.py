"""pgvector backend backed by Postgres and the ``pgvector`` extension.

Uses ``psycopg`` (v3) to manage collections as tables with a ``vector`` column
and performs nearest-neighbour search with the ``<->`` / ``<=>`` distance
operators. Install with the ``pgvector`` extra::

    pip install "vector-database-platform[pgvector]"
"""

from __future__ import annotations

import json

try:  # pragma: no cover - exercised only when the optional dep is installed
    import psycopg
except ImportError:  # pragma: no cover
    psycopg = None  # type: ignore[assignment]

from vector_platform.base import VectorBackend
from vector_platform.logging_config import get_logger
from vector_platform.models import CollectionSpec, DistanceMetric, QueryResult, VectorRecord

logger = get_logger(__name__)

# Map our metric enum to the pgvector distance operator used in ORDER BY.
_METRIC_OPERATOR: dict[DistanceMetric, str] = {
    DistanceMetric.COSINE: "<=>",
    DistanceMetric.EUCLIDEAN: "<->",
    DistanceMetric.DOT: "<#>",
}


class PgVectorBackend(VectorBackend):
    """Vector backend using Postgres + the ``pgvector`` extension."""

    name = "pgvector"

    def __init__(self, dsn: str, dimension: int = 1536) -> None:
        """Create the backend.

        Args:
            dsn: libpq connection string, e.g. ``postgresql://user:pw@host/db``.
            dimension: Default vector dimension for created tables.
        """
        self._dsn = dsn
        self._dimension = dimension
        self._conn: "psycopg.Connection | None" = None
        self._metrics: dict[str, DistanceMetric] = {}

    def _connect(self) -> "psycopg.Connection":
        """Return a live connection, opening one lazily on first use."""
        if psycopg is None:  # pragma: no cover
            raise RuntimeError(
                "psycopg is not installed; install the 'pgvector' extra to use this backend"
            )
        if self._conn is None or self._conn.closed:
            logger.info("opening pgvector connection", extra={"backend": self.name})
            self._conn = psycopg.connect(self._dsn, autocommit=True)
            with self._conn.cursor() as cur:
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
        return self._conn

    def create_collection(self, spec: CollectionSpec) -> None:
        conn = self._connect()
        self._metrics[spec.name] = spec.metric
        with conn.cursor() as cur:
            cur.execute(
                f'CREATE TABLE IF NOT EXISTS "{spec.name}" ('
                "id TEXT PRIMARY KEY, "
                f"embedding vector({spec.dimension}), "
                "metadata JSONB NOT NULL DEFAULT '{}'::jsonb)"
            )
            cur.execute(
                f'CREATE INDEX IF NOT EXISTS "{spec.name}_embedding_idx" '
                f'ON "{spec.name}" USING hnsw (embedding vector_cosine_ops)'
            )

    def delete_collection(self, name: str) -> None:
        conn = self._connect()
        with conn.cursor() as cur:
            cur.execute(f'DROP TABLE IF EXISTS "{name}"')
        self._metrics.pop(name, None)

    def upsert(self, collection: str, records: list[VectorRecord]) -> int:
        conn = self._connect()
        with conn.cursor() as cur:
            for record in records:
                cur.execute(
                    f'INSERT INTO "{collection}" (id, embedding, metadata) '
                    "VALUES (%s, %s, %s) "
                    "ON CONFLICT (id) DO UPDATE SET "
                    "embedding = EXCLUDED.embedding, metadata = EXCLUDED.metadata",
                    (record.id, str(record.vector), json.dumps(record.metadata)),
                )
        return len(records)

    def query(
        self,
        collection: str,
        vector: list[float],
        top_k: int = 10,
    ) -> list[QueryResult]:
        conn = self._connect()
        operator = _METRIC_OPERATOR[self._metrics.get(collection, DistanceMetric.COSINE)]
        results: list[QueryResult] = []
        with conn.cursor() as cur:
            cur.execute(
                f'SELECT id, metadata, embedding {operator} %s AS score '
                f'FROM "{collection}" ORDER BY score ASC LIMIT %s',
                (str(vector), top_k),
            )
            for row in cur.fetchall():
                results.append(QueryResult(id=row[0], score=float(row[2]), metadata=row[1] or {}))
        return results

    def delete(self, collection: str, ids: list[str]) -> int:
        conn = self._connect()
        with conn.cursor() as cur:
            cur.execute(f'DELETE FROM "{collection}" WHERE id = ANY(%s)', (ids,))
            return cur.rowcount if cur.rowcount and cur.rowcount > 0 else len(ids)

    def health(self) -> bool:
        try:
            conn = self._connect()
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception:  # pragma: no cover - depends on a live server
            logger.warning("pgvector health check failed", extra={"backend": self.name})
            return False
