output "release_name" {
  description = "Name of the deployed Helm release."
  value       = helm_release.this.name
}

output "namespace" {
  description = "Namespace the store was deployed into."
  value       = helm_release.this.namespace
}

output "backend" {
  description = "The vector store backend that was deployed."
  value       = var.backend
}

output "status" {
  description = "Helm release status."
  value       = helm_release.this.status
}
