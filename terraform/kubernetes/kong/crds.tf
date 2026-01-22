/*
This Terraform configuration fetches and applies the Gateway API CRDs that are needed for kong ingress controller
*/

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

data "http" "gateway_api" {
  url = "https://github.com/kubernetes-sigs/gateway-api/releases/download/${local.gateway_api_version}/standard-install.yaml"
}

locals {
  gateway_api_version = "v1.3.0"
  resp                = data.http.gateway_api.response_body
  docs                = provider::kubernetes::manifest_decode_multi(local.resp)
  crds                = [for d in local.docs : d if d.kind == "CustomResourceDefinition"]
  rest                = [for d in local.docs : d if d.kind != "CustomResourceDefinition"]
}

resource "kubectl_manifest" "gateway_crds" {
  for_each  = { for d in local.crds : d.metadata.name => d }
  yaml_body = yamlencode(each.value)
  lifecycle { prevent_destroy = true }
}

resource "kubectl_manifest" "gateway_rest" {
  for_each   = { for d in local.rest : "${d.kind}:${try(d.metadata.namespace, "cluster")}:${d.metadata.name}" => d }
  yaml_body  = yamlencode(each.value)
  depends_on = [kubectl_manifest.gateway_crds]
}

