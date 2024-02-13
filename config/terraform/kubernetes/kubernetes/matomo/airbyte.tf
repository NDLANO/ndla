locals {
  airbyte_chart_version = trimspace(file("${path.module}/airbyte-helm-chart-version.txt"))
}

resource "helm_release" "airbyte" {
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = local.matomo_namespace
}
