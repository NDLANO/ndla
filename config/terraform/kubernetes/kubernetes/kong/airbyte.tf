locals {
  airbyte_namespace = "airbyte-v2"
}

resource "kubectl_manifest" "airbyte-basic-auth" {
  depends_on = [helm_release.kong-ingress-controller]
  count      = var.enable_matomo ? 1 : 0
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "airbyte-basic-auth"
      namespace = local.airbyte_namespace
    }
    plugin = "basic-auth"
    config = { hide_credentials = true }
  })
}

resource "kubectl_manifest" "airbyte-consumer" {
  depends_on = [helm_release.kong-ingress-controller]
  count      = var.enable_matomo ? 1 : 0
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongConsumer"
    metadata = {
      name      = "airbyte-user"
      namespace = local.airbyte_namespace
      annotations = {
        "kubernetes.io/ingress.class" = "kong"
      }
    }
    username    = "airbyte-user"
    credentials = ["airbyte-auth-credentials"]
  })
}
