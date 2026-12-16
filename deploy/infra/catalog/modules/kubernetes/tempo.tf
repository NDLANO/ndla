locals {
  tempo_local_storage_settings = {
    local = { path = "/var/tempo/traces" }
  }
  tempo_aws_storage_settings = local.is_aws ? {
    s3 = {
      bucket   = local.environment.tempo-s3-bucket-name
      region   = local.environment.tempo-s3-bucket-region
      endpoint = "s3.${local.environment.tempo-s3-bucket-region}.amazonaws.com"
    }
  } : {}
  tempo_trace_storage = merge(
    {
      backend = local.is_aws ? "s3" : "local"
      wal     = { path = "/var/tempo/wal" }
    },
    local.is_aws ? local.tempo_aws_storage_settings : local.tempo_local_storage_settings,
  )

  tempo_values = {
    fullnameOverride = "tempo"

    serviceAccount = {
      create = true
      name   = "tempo"
    }

    tempo = {
      # Primary trace retention (90d)
      retention = "2160h"
      storage = {
        trace = local.tempo_trace_storage
      }

      receivers = {
        otlp = {
          protocols = {
            grpc = { endpoint = "0.0.0.0:4317" }
            http = { endpoint = "0.0.0.0:4318" }
          }
        }
      }

      metricsGenerator = {
        enabled = true
        storage = {
          path = "/var/tempo/generator/wal"
          remote_write = [
            {
              url            = "http://monitoring-stack-kube-prom-prometheus.monitoring.svc.cluster.local:9090/api/v1/write"
              send_exemplars = true
            }
          ]
        }
      }

      overrides = {
        defaults = {
          metrics_generator = {
            processors          = ["service-graphs", "span-metrics"]
            trace_id_label_name = "trace_id"
          }
        }
      }
    }

    persistence = {
      enabled = false
    }
  }
}

resource "helm_release" "tempo" {
  chart      = "tempo"
  name       = "tempo"
  repository = "https://grafana-community.github.io/helm-charts"
  version    = "3.2.2"
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values     = [yamlencode(local.tempo_values)]
}

resource "kubernetes_secret" "grafana-tempo-datasource" {
  metadata {
    name      = "grafana-tempo-datasource"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_datasource = "1"
    }
  }

  data = {
    "tempo-datasource.yaml" = <<EOF
apiVersion: 1
datasources:
  - name: Tempo
    type: tempo
    uid: tempo
    access: proxy
    url: http://tempo.monitoring.svc.cluster.local:3200
    jsonData:
      serviceMap:
        datasourceUid: prometheus
      tracesToMetrics:
        datasourceUid: prometheus
        spanStartTimeShift: -30m
        spanEndTimeShift: 30m
        tags:
          - key: service.name
            value: service
        queries:
          - name: Requests / s
            query: 'sum(rate(traces_spanmetrics_calls_total{$$__tags, span_kind="SPAN_KIND_SERVER"}[5m]))'
          - name: Error rate
            query: 'sum(rate(traces_spanmetrics_calls_total{$$__tags, span_kind="SPAN_KIND_SERVER", status_code="STATUS_CODE_ERROR"}[5m])) / sum(rate(traces_spanmetrics_calls_total{$$__tags, span_kind="SPAN_KIND_SERVER"}[5m]))'
          - name: p95 latency
            query: 'histogram_quantile(0.95, sum by (le) (rate(traces_spanmetrics_latency_bucket{$$__tags, span_kind="SPAN_KIND_SERVER"}[5m])))'
EOF
  }
}
