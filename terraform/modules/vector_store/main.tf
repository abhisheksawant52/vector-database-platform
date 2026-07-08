terraform {
  required_providers {
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.13"
    }
  }
}

# Deploy the selected vector store (and optional admin API) via the local chart.
resource "helm_release" "this" {
  name      = var.release_name
  namespace = var.namespace
  chart     = var.chart_path
  version   = var.chart_version

  # Fail the apply if the release does not become ready.
  wait    = true
  timeout = 600

  set {
    name  = "backend"
    value = var.backend
  }

  set {
    name  = "store.persistence.size"
    value = var.storage_size
  }

  set {
    name  = "api.enabled"
    value = tostring(var.api_enabled)
  }

  dynamic "set" {
    for_each = var.extra_set
    content {
      name  = set.key
      value = set.value
    }
  }
}
