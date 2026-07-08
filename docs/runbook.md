# Operations Runbook

Operational procedures for deploying and running the vector database platform.
All commands assume `kubectl` is pointed at the target cluster and the chart is
installed from the repository root.

## Contents

- [Deploy a backend](#deploy-a-backend)
- [Health checks](#health-checks)
- [Scaling](#scaling)
- [Backup and restore](#backup-and-restore)
- [Reindexing](#reindexing)
- [Upgrades and rollback](#upgrades-and-rollback)
- [Troubleshooting](#troubleshooting)

## Deploy a backend

The chart deploys exactly one store, chosen by `backend`.

```bash
# Qdrant (default)
helm install vp ./helm --set backend=qdrant

# Weaviate
helm install vp ./helm --set backend=weaviate

# pgvector (supply a real password)
helm install vp ./helm \
  --set backend=pgvector \
  --set store.auth.postgresPassword=<STRONG_PASSWORD>
```

For managed pgvector on AWS RDS, use Terraform instead:

```bash
cd terraform
terraform init
terraform apply -var-file=environments/prod.tfvars
```

## Health checks

```bash
# Via the admin API (if api.enabled=true)
kubectl port-forward svc/vp-vector-database-platform-api 8000:8000
curl -s localhost:8000/health   # liveness
curl -s localhost:8000/ready    # readiness — checks the backend

# Via the CLI
VECTOR_BACKEND=qdrant vector-platform health
```

## Scaling

- **Admin API** (stateless): scale the Deployment freely.

  ```bash
  kubectl scale deploy/vp-vector-database-platform-api --replicas=3
  ```

- **Vector store** (stateful): scaling depends on the backend.
  - Qdrant/Weaviate support clustering — increase `store.replicas` and follow
    the backend's clustering docs before serving multi-replica reads.
  - Single-node pgvector scales vertically; increase `store.resources` and PVC
    size, or move to managed RDS with a read replica.

## Backup and restore

- **pgvector**: logical dumps.

  ```bash
  kubectl exec -it sts/vp-vector-database-platform-pgvector -- \
    pg_dump -U postgres vectors > backup.sql
  # restore
  kubectl exec -i sts/vp-vector-database-platform-pgvector -- \
    psql -U postgres vectors < backup.sql
  ```

- **Qdrant**: use snapshots (`POST /collections/<name>/snapshots`) and copy the
  resulting file off the PVC.
- **Weaviate**: use the backup module (`POST /v1/backups/<backend>`).
- **Managed RDS pgvector**: rely on automated snapshots
  (`backup_retention_period`) plus point-in-time recovery.

## Reindexing

- **pgvector**: rebuild the HNSW index after large ingests.

  ```sql
  REINDEX INDEX CONCURRENTLY "documents_embedding_idx";
  ```

- **Qdrant/Weaviate**: trigger optimizers/compaction per the backend API, or
  recreate the collection and re-`upsert` from source embeddings.

## Upgrades and rollback

```bash
helm upgrade vp ./helm --set backend=qdrant
helm history vp
helm rollback vp <REVISION>
```

Always take a backup before upgrading a stateful backend.

## Troubleshooting

| Symptom                        | Check                                                        |
| ------------------------------ | ----------------------------------------------------------- |
| `/ready` returns 503           | Store pod status, PVC bound, NetworkPolicy allows API pod   |
| CLI `health` false             | `VECTOR_BACKEND` and connection URL/DSN in the environment  |
| StatefulSet pod `Pending`      | PVC provisioning / StorageClass availability                |
| pgvector `extension not found` | Run `CREATE EXTENSION vector;` (auto-run by the backend)    |
| Connection refused             | Service name and port match the selected backend            |
