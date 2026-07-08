variable "release_name" {
  description = "Helm release name for the vector store."
  type        = string
  default     = "vector-store"
}

variable "namespace" {
  description = "Namespace to install the release into (must already exist)."
  type        = string
}

variable "chart_path" {
  description = "Local path to the vector-database-platform Helm chart."
  type        = string
}

variable "chart_version" {
  description = "Chart version to install."
  type        = string
}

variable "backend" {
  description = "Vector store backend: pgvector, qdrant, or weaviate."
  type        = string
}

variable "storage_size" {
  description = "Persistent volume size for the store StatefulSet."
  type        = string
  default     = "20Gi"
}

variable "api_enabled" {
  description = "Whether to deploy the optional admin/health API."
  type        = bool
  default     = true
}

variable "extra_set" {
  description = "Additional Helm values to set (key => value)."
  type        = map(string)
  default     = {}
}
