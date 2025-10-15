resource "kubectl_manifest" "route_blocking_plugin" {
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "route-blocking"
      namespace = local.service_namespace
    }
    plugin = "request-termination"
    config = {
      status_code = 503
      message     = "Temporary Unavailable"
    }
  })
}
