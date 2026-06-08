data "local_file" "tempo-version" {
  filename = "${path.module}/tempo-version.txt"
}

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
    local.is_aws ? local.tempo_aws_storage_settings : {},
    local.is_aws ? {} : local.tempo_local_storage_settings,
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
    }

    persistence = {
      enabled = false
    }
  }
}

resource "helm_release" "tempo" {
  chart      = "tempo"
  name       = "tempo"
  repository = local.helm_repositories.grafana_community.url
  version    = trimspace(data.local_file.tempo-version.content)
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
EOF
  }
}
