terraform {
  required_providers {
    http = {
      source = "hashicorp/http"
    }
    kubernetes = {
      source = "hashicorp/kubernetes"
    }
    kubectl = {
      source = "alekc/kubectl"
    }
    helm = {
      source = "hashicorp/helm"
    }
  }
}

locals {
  kgateway_namespace = kubernetes_namespace_v1.kgateway.metadata[0].name
  service_namespace  = "default"
  lookup_env         = var.env_name == "local" ? "test" : var.env_name
}

resource "kubernetes_namespace_v1" "kgateway" {
  metadata {
    name = "kgateway-system"
    labels = var.aws_count == 1 ? {
      "elbv2.k8s.aws/pod-readiness-gate-inject" = "enabled"
    } : {}
  }
}
