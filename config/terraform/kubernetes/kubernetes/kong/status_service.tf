resource "kubectl_manifest" "kong_status_service" {
  depends_on = [helm_release.kong-ingress-controller]

  yaml_body = yamlencode({
    apiVersion = "v1"
    kind       = "Service"
    metadata = {
      name      = "kong-gateway-status"
      namespace = local.kong_namespace
      labels = {
        "prometheus-enabled" = "true"
      }
    }
    spec = {
      type = "ClusterIP"
      selector = {
        "app.kubernetes.io/name"      = "gateway"
        "app.kubernetes.io/component" = "app"
        "app.kubernetes.io/instance"  = "kong"
      }
      ports = [{
        name       = "http"
        port       = 8100
        targetPort = 8100
        protocol   = "TCP"
      }]
    }
  })
}
