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
    file("${path.module}/prometheus-values.yaml")
  ]
}
