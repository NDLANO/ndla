data "aws_caller_identity" "current" {}
locals {
  domain_name = "${replace(var.env_name, "_", "-")}-${var.component_name}"
}

resource "helm_release" "helm-es-np" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.domain_name}-np-elasticsearch"
  timeout    = "600"

  version = "6.8.12"

  set {
    name  = "updateStrategy"
    value = "OnDelete"
  }

  set {
    name  = "clusterName"
    value = "${local.domain_name}-np"
  }

  set {
    name  = "image"
    value = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/search-engine"
  }

  set {
    name  = "imageTag"
    value = "d63726c"
  }

  set {
    name  = "persistence.enabled"
    value = "false"
  }
}

resource "helm_release" "helm-es-7" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.domain_name}-7-elasticsearch"
  timeout    = "600"

  version = "7.16.2"

  values = [
    file("${path.module}/elasticsearch-values.yaml")
  ]

  set {
    name  = "clusterName"
    value = "${local.domain_name}-7"
  }
}
