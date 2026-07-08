# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Unified `vector_platform` client with a `VectorClient` facade and
  `get_backend` factory across pgvector, Qdrant, and Weaviate backends.
- `vector-platform` CLI with `create-collection`, `upsert`, `query`, and
  `health` subcommands.
- Optional FastAPI admin API exposing `/health` and `/ready`.
- Helm chart deploying the selected store as a StatefulSet with PVC, Service,
  ConfigMap/Secret, ServiceAccount, NetworkPolicy, and PodDisruptionBudget, plus
  the optional admin API.
- Terraform root module (`kubernetes_namespace` + `helm_release` via a
  `vector_store` submodule) with an optional managed AWS RDS pgvector instance
  and `dev`/`prod` environments.
- Kustomize base with `dev`/`prod` overlays.
- Multi-stage, non-root Dockerfile with a health check.
- Documentation (README with architecture diagrams, operations runbook),
  CI pipeline, pre-commit hooks, and open-source project files.
