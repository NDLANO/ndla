locals {
  airbyte_chart_version = "0.53.31"
}

resource "helm_release" "airbyte" {
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = local.matomo_namespace
}
