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
  kgateway_namespace    = var.gateway.namespace
  gateway_name          = var.gateway.edge_gateway_name
  internal_gateway_name = var.gateway.internal_gateway_name
  jwt_sub_header        = var.gateway.jwt_sub_header
  service_namespace     = "default"
  lookup_env            = var.env_name == "local" ? "test" : var.env_name
}
