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

  version = "7.16.2"

  set {
    name  = "updateStrategy"
    value = "OnDelete"
  }

  // The default limit in `values.yaml` file of the chart is 2G
  // See: https://github.com/elastic/helm-charts/blob/7.16/elasticsearch/values.yaml#L83
  set {
    name  = "esJavaOpts"
    value = "-Xmx2g -Xms2g"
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
    value = "9062bdb"
  }

  set {
    name  = "persistence.enabled"
    value = "false"
  }
}
