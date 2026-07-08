# Architecture

The vector database platform has two cooperating halves:

1. A **unified Python client** (`vector_platform`) that exposes one interface
   (`create_collection` / `upsert` / `query` / `delete` / `health`) over three
   pluggable backends.
2. **Infrastructure** (Helm + Terraform + Kustomize) that provisions and
   operates the chosen vector store, plus an optional admin/health API.

## Client data flow

```mermaid
flowchart TD
    App[Application code] --> VC[VectorClient facade]
    CLI[vector-platform CLI] --> VC
    API[FastAPI admin/health API] --> VC
    VC --> Factory[get_backend factory]
    Factory -->|VECTOR_BACKEND| Base[VectorBackend ABC]
    Base --> PG[PgVectorBackend]
    Base --> QD[QdrantBackend]
    Base --> WV[WeaviateBackend]
    PG --> PGDB[(Postgres + pgvector)]
    QD --> QDDB[(Qdrant)]
    WV --> WVDB[(Weaviate)]
```

## Deployment topology

```mermaid
flowchart LR
    subgraph K8s[Kubernetes namespace: vector-platform]
        SS[(PVC-backed store: pgvector | qdrant | weaviate)]
        APIsvc[Admin API Deployment] -->|ClusterIP| SS
        NP[NetworkPolicy] -.restricts.-> SS
        PDB[PodDisruptionBudget] -.protects.-> SS
    end
    Helm[Helm chart] --> K8s
    TF[Terraform] --> Helm
    TF --> RDS[(Optional: AWS RDS pgvector)]
```

## Components

- **`VectorClient`** — backend-agnostic facade used by applications.
- **`get_backend`** — factory selecting the backend from configuration
  (`VECTOR_BACKEND`).
- **`VectorBackend` (ABC)** — the contract every backend implements.
- **Backends** — `PgVectorBackend` (psycopg + `<->`/`<=>` operators),
  `QdrantBackend` (`qdrant-client`), `WeaviateBackend` (`weaviate-client` v4).
- **Admin API** — optional FastAPI app exposing `/health` and `/ready`.
- **Helm chart** — deploys the selected store as a StatefulSet with a PVC,
  Service, ConfigMap/Secret, ServiceAccount, NetworkPolicy, and PDB, plus the
  optional admin API Deployment.
- **Terraform** — `kubernetes_namespace` + `helm_release` (via the
  `vector_store` submodule) and an optional managed AWS RDS pgvector instance.
- **Kustomize** — a base plus `dev`/`prod` overlays mirroring the Helm naming.

## Design notes

- Backends connect lazily, so constructing a client (and the factory) never
  requires a live server — this keeps unit tests and CLI startup fast.
- Optional client SDKs (`psycopg`, `qdrant-client`, `weaviate-client`) are
  installed via extras and imported defensively so the core package imports
  without them.
- All names (release, service, image, namespace, port 8000) are kept consistent
  across the client, Helm chart, Kustomize manifests, Terraform, and CI.
