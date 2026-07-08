# Vector Database Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/vector-database-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/vector-database-platform/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Helm](https://img.shields.io/badge/Helm-chart-0F1689.svg)](helm/)

Deploy **and** operate vector stores from one place. This project ships a
unified Python client that speaks to **pgvector**, **Qdrant**, and **Weaviate**
through a single interface, plus the **Helm** chart and **Terraform** needed to
provision and run those stores in Kubernetes or on managed infrastructure.

## Overview

Teams adopting vector search often start with one backend and later need
another — pgvector for transactional locality, Qdrant for high-throughput ANN,
or Weaviate for its object model. Rewiring application code for each is costly.

This platform decouples application code from the backend. Your code talks to a
backend-agnostic `VectorClient` (`create_collection` / `upsert` / `query` /
`delete` / `health`); the concrete store is selected at runtime by the
`VECTOR_BACKEND` environment variable. The same repository provides the
infrastructure to stand up whichever store you choose — a Helm chart that
deploys the store as a StatefulSet, and Terraform that wires it into a cluster
(or provisions managed pgvector on AWS RDS).

It is aimed at platform and ML engineers who want a portable client and a
repeatable, reviewable way to run the underlying vector databases.

## Architecture

```mermaid
flowchart TD
    App[Application / CLI / Admin API] --> VC[VectorClient facade]
    VC --> Factory[get_backend factory]
    Factory -->|VECTOR_BACKEND| Base[VectorBackend ABC]
    Base --> PG[PgVectorBackend]
    Base --> QD[QdrantBackend]
    Base --> WV[WeaviateBackend]
    PG --> PGDB[(Postgres + pgvector)]
    QD --> QDDB[(Qdrant)]
    WV --> WVDB[(Weaviate)]
```

Components:

- **`VectorClient`** — the backend-agnostic facade applications use.
- **`get_backend`** — factory that selects a backend from configuration.
- **`VectorBackend` (ABC)** — the contract every backend implements.
- **Backends** — `pgvector` (psycopg), `qdrant` (`qdrant-client`), and
  `weaviate` (`weaviate-client` v4).
- **CLI** — `vector-platform` for collection management and queries.
- **Admin API** — optional FastAPI app with `/health` and `/ready`.
- **Infra** — Helm chart, Terraform root module, and Kustomize overlays.

See [`architecture/architecture.md`](architecture/architecture.md) for the
deployment topology and design notes.

## Features

- Unified `upsert` / `query` / `delete` / `create_collection` / `health` API
  across three vector stores.
- Runtime backend selection via `VECTOR_BACKEND` — no code changes to switch.
- Typed models (`VectorRecord`, `QueryResult`, `CollectionSpec`,
  `DistanceMetric`) shared by every backend.
- `vector-platform` CLI: `create-collection`, `upsert` (from JSON),
  `query`, `health`.
- Optional FastAPI admin/health service for probes and dashboards.
- Production-ready Helm chart: StatefulSet + PVC, Service, ConfigMap/Secret,
  ServiceAccount, NetworkPolicy, and PodDisruptionBudget.
- Terraform to deploy in-cluster (Helm) or on managed AWS RDS pgvector, with
  `dev`/`prod` environments and a reusable `vector_store` module.
- Kustomize base + `dev`/`prod` overlays mirroring the Helm naming.
- Multi-stage, non-root Docker image with a container health check.

## Tech Stack

Python 3.11+ · pydantic · pydantic-settings · Click · FastAPI (optional) ·
psycopg / qdrant-client / weaviate-client · Helm · Terraform · Kustomize ·
Docker · GitHub Actions

## Getting Started

### Prerequisites

- Python 3.11+
- A running vector store (or use the Helm chart / Terraform below)
- Optional: `helm`, `terraform`, `kubectl`, Docker

### Install

Install the core library plus the extra(s) for the backend you use:

```bash
python -m pip install -e ".[qdrant]"      # or .[pgvector] / .[weaviate]
python -m pip install -e ".[dev,api]"     # dev tooling + admin API
```

### Configure

```bash
cp .env.example .env
# edit VECTOR_BACKEND and the matching connection URL/DSN
```

### Use the client

```python
from vector_platform import VectorClient
from vector_platform.models import CollectionSpec, VectorRecord

client = VectorClient()  # backend chosen from VECTOR_BACKEND
client.create_collection(CollectionSpec(name="documents", dimension=1536))
client.upsert("documents", [VectorRecord(id="doc-1", vector=[0.1] * 1536,
                                         metadata={"source": "readme"})])
hits = client.query("documents", [0.1] * 1536, top_k=5)
```

### Use the CLI

```bash
vector-platform health
vector-platform create-collection documents --dimension 1536 --metric cosine
vector-platform upsert documents records.json
vector-platform query documents --vector query.json --top-k 5
```

### Run the admin API

```bash
uvicorn vector_platform.api:app --host 0.0.0.0 --port 8000
curl localhost:8000/ready
```

## Project Structure

```text
vector-database-platform/
├── src/vector_platform/       # unified client library
│   ├── client.py              # VectorClient facade + get_backend factory
│   ├── base.py                # VectorBackend ABC
│   ├── backends/              # pgvector / qdrant / weaviate implementations
│   ├── config.py              # pydantic-settings configuration
│   ├── models.py              # VectorRecord / QueryResult / CollectionSpec
│   ├── cli.py                 # vector-platform CLI
│   └── api.py                 # optional FastAPI admin/health app
├── tests/                     # pytest unit tests
├── helm/                      # Helm chart deploying the selected store
├── terraform/                 # root module + vector_store submodule + envs
├── kubernetes/                # kustomize base + dev/prod overlays
├── architecture/              # architecture docs and diagrams
├── docs/                      # operations runbook
├── Dockerfile                 # multi-stage, non-root image
└── pyproject.toml             # packaging, ruff/black/pytest config
```

## Configuration

Configuration is read from the environment (see [`.env.example`](.env.example)).

| Variable             | Description                                    | Default                                             |
| -------------------- | ---------------------------------------------- | --------------------------------------------------- |
| `VECTOR_BACKEND`     | Active backend: `pgvector`/`qdrant`/`weaviate` | `qdrant`                                            |
| `PGVECTOR_DSN`       | libpq DSN for pgvector                          | `postgresql://postgres:postgres@localhost:5432/vectors` |
| `QDRANT_URL`         | Qdrant base URL                                 | `http://localhost:6333`                             |
| `QDRANT_API_KEY`     | Qdrant API key (optional)                       | _unset_                                             |
| `WEAVIATE_URL`       | Weaviate base URL                               | `http://localhost:8080`                             |
| `WEAVIATE_API_KEY`   | Weaviate API key (optional)                     | _unset_                                             |
| `DEFAULT_DIMENSION`  | Default embedding dimension                     | `1536`                                              |
| `DEFAULT_COLLECTION` | Default collection/table name                   | `documents`                                         |
| `LOG_LEVEL`          | Log level                                       | `INFO`                                              |

## Deployment

### Helm

```bash
# Deploy Qdrant (default backend)
helm install vp ./helm --set backend=qdrant

# Deploy pgvector with a real password
helm install vp ./helm --set backend=pgvector \
  --set store.auth.postgresPassword=<STRONG_PASSWORD>
```

The chart deploys the selected store as a StatefulSet with persistence and the
optional admin API. See [`helm/values.yaml`](helm/values.yaml) for all options.

### Terraform

```bash
cd terraform
terraform init
terraform apply -var-file=environments/dev.tfvars
```

Terraform creates the namespace and installs the Helm chart via the
`vector_store` module. Set `enable_managed_pgvector=true` to also provision an
AWS RDS PostgreSQL instance with pgvector.

### Kustomize

```bash
kubectl apply -k kubernetes/overlays/dev
```

Operational procedures (backup/restore, scaling, reindex) are documented in the
[runbook](docs/runbook.md).

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request.

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md). Do not
open public issues for security reports.

## License

Released under the [MIT License](LICENSE).
