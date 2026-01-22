resource "kubectl_manifest" "prometheus-plugin" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongClusterPlugin"
    metadata = {
      name      = "prometheus-metrics"
      namespace = local.kong_namespace
      labels = {
        global = "true"
      }
    }
    plugin = "prometheus"
    config = {
      "per_consumer"        = false
      "status_code_metrics" = true
      "latency_metrics"     = true
      "bandwidth_metrics"   = true
    }
  })
}
