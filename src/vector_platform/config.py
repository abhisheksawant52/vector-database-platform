"""Runtime configuration for the vector platform client.

Settings are loaded from environment variables (optionally via a ``.env`` file)
using ``pydantic-settings``. See ``.env.example`` for the full list of supported
variables and their defaults.
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class BackendName(str, Enum):
    """Supported vector store backends."""

    PGVECTOR = "pgvector"
    QDRANT = "qdrant"
    WEAVIATE = "weaviate"


class Settings(BaseSettings):
    """Environment-driven configuration for :class:`~vector_platform.client.VectorClient`.

    Attributes:
        backend: The active backend implementation to route calls to.
        pgvector_dsn: libpq-style connection string for a Postgres/pgvector server.
        qdrant_url: Base HTTP URL of a Qdrant instance.
        qdrant_api_key: Optional API key for a secured Qdrant deployment.
        weaviate_url: Base HTTP URL of a Weaviate instance.
        weaviate_api_key: Optional API key for a secured Weaviate deployment.
        default_dimension: Default embedding dimension used when creating collections.
        default_collection: Default collection/table name used by the CLI and API.
        log_level: Root log level (``DEBUG``, ``INFO``, ``WARNING``, ``ERROR``).
    """

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    backend: BackendName = Field(default=BackendName.QDRANT, alias="VECTOR_BACKEND")

    # pgvector
    pgvector_dsn: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/vectors",
        alias="PGVECTOR_DSN",
    )

    # Qdrant
    qdrant_url: str = Field(default="http://localhost:6333", alias="QDRANT_URL")
    qdrant_api_key: str | None = Field(default=None, alias="QDRANT_API_KEY")

    # Weaviate
    weaviate_url: str = Field(default="http://localhost:8080", alias="WEAVIATE_URL")
    weaviate_api_key: str | None = Field(default=None, alias="WEAVIATE_API_KEY")

    # Shared defaults
    default_dimension: int = Field(default=1536, alias="DEFAULT_DIMENSION")
    default_collection: str = Field(default="documents", alias="DEFAULT_COLLECTION")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")


def get_settings() -> Settings:
    """Return a freshly loaded :class:`Settings` instance."""

    return Settings()
