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
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}

locals {
  kong_namespace = kubernetes_namespace_v1.kong.metadata[0].name
  lookup_env     = var.env_name == "local" ? "test" : var.env_name
}

resource "kubernetes_namespace_v1" "kong" {
  metadata {
    name = "kong"
  }
}

removed {
  from = kubectl_manifest.gateway_crds
  lifecycle {
    destroy = false
  }
}
