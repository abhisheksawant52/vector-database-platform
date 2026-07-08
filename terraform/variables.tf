variable "environment" {
  description = "Deployment environment name (e.g. dev, prod)."
  type        = string
  default     = "dev"
}

variable "kubeconfig_path" {
  description = "Path to the kubeconfig file used by the kubernetes/helm providers."
  type        = string
  default     = "~/.kube/config"
}

variable "kube_context" {
  description = "Kubeconfig context to target. Empty uses the current context."
  type        = string
  default     = ""
}

variable "namespace" {
  description = "Kubernetes namespace to deploy the vector store into."
  type        = string
  default     = "vector-platform"
}

variable "backend" {
  description = "Vector store backend to deploy in-cluster: pgvector, qdrant, or weaviate."
  type        = string
  default     = "qdrant"

  validation {
    condition     = contains(["pgvector", "qdrant", "weaviate"], var.backend)
    error_message = "backend must be one of: pgvector, qdrant, weaviate."
  }
}

variable "chart_version" {
  description = "Version of the vector-database-platform Helm chart to install."
  type        = string
  default     = "0.1.0"
}

variable "chart_path" {
  description = "Local path to the Helm chart."
  type        = string
  default     = "../helm"
}

variable "store_storage_size" {
  description = "Persistent volume size requested by the vector store StatefulSet."
  type        = string
  default     = "20Gi"
}

variable "enable_managed_pgvector" {
  description = "When true, provision a managed AWS RDS PostgreSQL instance with pgvector."
  type        = bool
  default     = false
}

variable "aws_region" {
  description = "AWS region for the optional managed pgvector (RDS) instance."
  type        = string
  default     = "us-east-1"
}

variable "rds_instance_class" {
  description = "Instance class for the managed pgvector RDS instance."
  type        = string
  default     = "db.t3.medium"
}

variable "rds_allocated_storage" {
  description = "Allocated storage (GiB) for the managed pgvector RDS instance."
  type        = number
  default     = 50
}

variable "rds_username" {
  description = "Master username for the managed pgvector RDS instance."
  type        = string
  default     = "vectors"
}

variable "rds_password" {
  description = "Master password for the managed pgvector RDS instance."
  type        = string
  default     = ""
  sensitive   = true
}

variable "rds_subnet_ids" {
  description = "Subnet IDs for the RDS DB subnet group (required when enable_managed_pgvector = true)."
  type        = list(string)
  default     = []
}

variable "rds_vpc_security_group_ids" {
  description = "Security group IDs attached to the managed pgvector RDS instance."
  type        = list(string)
  default     = []
}
