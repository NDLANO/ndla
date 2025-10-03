locals {
  airbyte_namespace = "airbyte"
}

resource "kubectl_manifest" "airbyte-basic-auth" {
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
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongConsumer"
    metadata = {
      name      = "airbyte-user"
      namespace = local.airbyte_namespace
    }
    annotations = {
      "kubernetes.io/ingress.class" = "kong"
    }
    username    = "airbyte-user"
    credentials = ["airbyte-auth-credentials"]
  })
}
