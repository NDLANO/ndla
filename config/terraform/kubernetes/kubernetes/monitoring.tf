resource "kubernetes_namespace" "monitoring-namespace" {
  metadata {
    name = "monitoring"
  }
}

// https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
resource "helm_release" "kube-prometheus-stack" {
  chart      = "kube-prometheus-stack"
  name       = "monitoring-stack"
  repository = local.helm_repositories.prometheus_community.url
  version    = "58.0.0"
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values = [
    file("${path.module}/monitoring-config/prometheus-values.yaml")
  ]

  set {
    name  = "grafana.adminPassword"
    value = local.grafana_password
  }
}

resource "kubernetes_config_map" "prometheus-rules" {
  metadata {
    name      = "grafana-dashboard"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_dashboard = "1"
    }
  }
  data = {
    "new-dashboard.json" = file("${path.module}/monitoring-config/grafana-dashboard.json")
  }
}
