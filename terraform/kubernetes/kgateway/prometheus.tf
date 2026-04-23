resource "kubectl_manifest" "kgateway_proxy_pod_monitor" {
  yaml_body = yamlencode({
    apiVersion = "monitoring.coreos.com/v1"
    kind       = "PodMonitor"
    metadata = {
      name      = "kgateway"
      namespace = "monitoring"
      labels = {
        release = "monitoring-stack"
      }
    }
    spec = {
      namespaceSelector = {
        matchNames = [local.kgateway_namespace]
      }
      selector = {
        matchLabels = {
          kgateway = "kube-gateway"
        }
      }
      podMetricsEndpoints = [
        {
          port     = "http-monitoring"
          path     = "/metrics"
          interval = "15s"
        },
      ]
    }
  })
}
