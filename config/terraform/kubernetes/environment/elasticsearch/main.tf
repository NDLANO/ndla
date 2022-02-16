data "aws_caller_identity" "current" {}
locals {
  domain_name = "${replace(var.env_name, "_", "-")}-${var.component_name}"
}

resource "helm_release" "helm-es-7" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.domain_name}-7-elasticsearch"
  timeout    = "600"

  version = "7.16.2"

  values = [
    file("${path.module}/elasticsearch-values.yaml"),
    jsonencode({ resources = var.resources })
  ]

  set {
    name  = "clusterName"
    value = "${local.domain_name}-7"
  }

  set {
    name  = "replicas"
    value = var.num-cluster-pods
  }

  set {
    name  = "esJavaOpts"
    value = var.es-java-opts
  }
}
