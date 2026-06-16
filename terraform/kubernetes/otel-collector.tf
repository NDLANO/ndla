data "local_file" "otel-collector-version" {
  filename = "${path.module}/otel-collector-version.txt"
}

locals {
  otel_collector_values = {
    mode = "deployment"
    image = {
      repository = "otel/opentelemetry-collector-k8s"
    }
    config = {
      exporters = {
        otlp = {
          endpoint = "tempo.monitoring.svc.cluster.local:4317"
          tls = {
            insecure = true
          }
        }
      }
      receivers = {
        jaeger     = null
        prometheus = null
        zipkin     = null
      }
      service = {
        pipelines = {
          traces = {
            exporters = ["otlp"]
            receivers = ["otlp"]
          }
          metrics = null
          logs    = null
        }
      }
    }
  }
}

resource "helm_release" "opentelemetry-collector" {
  chart      = "opentelemetry-collector"
  name       = "opentelemetry-collector"
  repository = local.helm_repositories.opentelemetry.url
  version    = trimspace(data.local_file.otel-collector-version.content)
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values     = [yamlencode(local.otel_collector_values)]

  depends_on = [helm_release.tempo]
}
