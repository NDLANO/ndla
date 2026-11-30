resource "kubectl_manifest" "https_redirect" {
  depends_on = [kubectl_manifest.kgateway_edge_gateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = "https-redirect-kgateway"
      namespace = local.kgateway_namespace
    }
    spec = {
      parentRefs = [
        {
          name        = local.gateway_name
          namespace   = local.kgateway_namespace
          sectionName = "http"
        }
      ]
      rules = [
        {
          filters = [
            {
              type = "RequestRedirect"
              requestRedirect = {
                scheme     = "https"
                statusCode = 301 // TODO: Change to 308 after updating Gateway API to v1.5?
              }
            }
          ]
        }
      ]
    }
  })
}
