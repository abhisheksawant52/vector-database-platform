provider "kubernetes" {
  config_path    = var.kubeconfig_path
  config_context = var.kube_context
}

provider "helm" {
  kubernetes {
    config_path    = var.kubeconfig_path
    config_context = var.kube_context
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "vector-database-platform"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
