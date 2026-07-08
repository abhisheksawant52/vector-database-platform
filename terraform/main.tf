locals {
  name_prefix = "vector-platform-${var.environment}"
}

# Namespace that hosts the in-cluster vector store and admin API.
resource "kubernetes_namespace" "this" {
  metadata {
    name = var.namespace
    labels = {
      "app.kubernetes.io/part-of" = "vector-database-platform"
      environment                 = var.environment
    }
  }
}

# In-cluster vector store deployed via the local Helm chart (submodule).
module "vector_store" {
  source = "./modules/vector_store"

  release_name  = local.name_prefix
  namespace     = kubernetes_namespace.this.metadata[0].name
  chart_path    = var.chart_path
  chart_version = var.chart_version
  backend       = var.backend
  storage_size  = var.store_storage_size
  api_enabled   = true
}

# ---------------------------------------------------------------------------
# Optional: managed pgvector via AWS RDS PostgreSQL.
# Enabled with `enable_managed_pgvector = true`. The pgvector extension is
# available on RDS PostgreSQL 15+; create it with `CREATE EXTENSION vector;`.
# ---------------------------------------------------------------------------
resource "aws_db_subnet_group" "pgvector" {
  count      = var.enable_managed_pgvector ? 1 : 0
  name       = "${local.name_prefix}-pgvector"
  subnet_ids = var.rds_subnet_ids
}

resource "aws_db_instance" "pgvector" {
  count = var.enable_managed_pgvector ? 1 : 0

  identifier     = "${local.name_prefix}-pgvector"
  engine         = "postgres"
  engine_version = "16.3"
  instance_class = var.rds_instance_class

  allocated_storage = var.rds_allocated_storage
  storage_type      = "gp3"
  storage_encrypted = true

  db_name  = "vectors"
  username = var.rds_username
  password = var.rds_password

  db_subnet_group_name   = aws_db_subnet_group.pgvector[0].name
  vpc_security_group_ids = var.rds_vpc_security_group_ids

  multi_az                = var.environment == "prod"
  backup_retention_period = var.environment == "prod" ? 14 : 3
  deletion_protection     = var.environment == "prod"
  skip_final_snapshot     = var.environment != "prod"

  apply_immediately = true
}
