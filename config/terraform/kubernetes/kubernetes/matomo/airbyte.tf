locals {
  airbyte_chart_version = trimspace(file("${path.module}/airbyte-helm-chart-version.txt"))
}

resource "helm_release" "airbyte" {
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = local.matomo_namespace

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "global.serviceAccountName"
    value = "airbyte-admin"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.create"
    value = "true"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.name"
    value = "airbyte-admin"
  }
}
