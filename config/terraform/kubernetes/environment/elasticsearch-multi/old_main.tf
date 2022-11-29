data "aws_caller_identity" "current" {}
locals {
  old_domain_name   = "${replace(var.env_name, "_", "-")}-${var.component_name}"
  old_cluster_name  = "${local.old_domain_name}-multi"
  old_chart_version = "7.17.3"
  old_endpoint      = "${local.old_cluster_name}-client.${var.elasticsearch_namespace}.svc.cluster.local:9200"
}

resource "helm_release" "helm-es-7-client-nodes" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.old_domain_name}-client-elasticsearch"
  timeout    = "600"

  version = local.old_chart_version

  values = [
    file("${path.module}/values/client.yaml"),
    jsonencode({ resources = var.resources })
  ]

  set {
    name  = "clusterName"
    value = local.old_cluster_name
  }

  set {
    name  = "replicas"
    value = 2
  }

  set {
    name  = "esJavaOpts"
    value = var.es-java-opts
  }
}

resource "helm_release" "helm-es-7-data-nodes" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.old_domain_name}-data-elasticsearch"
  timeout    = "600"

  version = local.old_chart_version

  values = [
    file("${path.module}/values/data.yaml"),
    jsonencode({ resources = var.resources })
  ]

  set {
    name  = "clusterName"
    value = local.old_cluster_name
  }

  set {
    name  = "replicas"
    value = var.data_node_count
  }

  set {
    name  = "esJavaOpts"
    value = var.es-java-opts
  }
}

resource "helm_release" "helm-es-7-master-nodes" {
  namespace  = var.elasticsearch_namespace
  chart      = "elasticsearch"
  repository = var.helm_repo_name
  name       = "${local.old_domain_name}-master-elasticsearch"
  timeout    = "600"

  version = local.old_chart_version

  values = [
    file("${path.module}/values/master.yaml"),
    jsonencode({ resources = var.resources })
  ]

  set {
    name  = "clusterName"
    value = local.old_cluster_name
  }

  set {
    name  = "replicas"
    value = 3
  }

  set {
    name  = "esJavaOpts"
    value = var.es-java-opts
  }
}
