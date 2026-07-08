output "namespace" {
  description = "Namespace the vector store was deployed into."
  value       = kubernetes_namespace.this.metadata[0].name
}

output "backend" {
  description = "The vector store backend that was deployed."
  value       = module.vector_store.backend
}

output "helm_release_status" {
  description = "Status of the vector store Helm release."
  value       = module.vector_store.status
}

output "managed_pgvector_endpoint" {
  description = "Endpoint of the managed pgvector RDS instance, if enabled."
  value       = var.enable_managed_pgvector ? aws_db_instance.pgvector[0].endpoint : null
}
