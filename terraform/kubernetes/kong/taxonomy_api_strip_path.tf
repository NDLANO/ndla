
resource "kubectl_manifest" "taxonomy-api-api-docs-strip-path" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "taxonomy-api-api-docs-strip-path"
      namespace = local.service_namespace
    }
    plugin = "request-transformer"
    config = {
      replace = {
        uri = "/api-docs"
      }
    }
  })
}
