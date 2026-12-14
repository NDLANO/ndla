locals {
  monitoring_affinity = local.is_aws ? {
    nodeAffinity = {
      requiredDuringSchedulingIgnoredDuringExecution = {
        nodeSelectorTerms = [
          {
            matchExpressions = [
              {
                key      = "topology.kubernetes.io/zone"
                operator = "In"
                values   = [local.environment.prometheus_volume_availability_zone]
              }
            ]
          }
        ]
      }
    }
  } : {}

  prometheus_service_monitors = [
    {
      name = "ndla-taxonomy-service-monitor"
      selector = {
        matchLabels = {
          component = "taxonomy-api"
        }
      }
      namespaceSelector = {
        matchNames = ["default"]
      }
      endpoints = [
        {
          port     = "management"
          path     = "/actuator/prometheus"
          interval = "15s"
        }
      ]
    },
    {
      name = "ndla-service-monitor"
      selector = {
        matchLabels = {
          "prometheus-enabled" = "true"
        }
      }
      namespaceSelector = {
        matchNames = ["default"]
      }
      endpoints = [
        {
          port     = "http"
          interval = "15s"
        }
      ]
    },
    {
      name = "ndla-kgateway-controller-service-monitor"
      selector = {
        matchLabels = {
          "app.kubernetes.io/component" = "controller"
        }
      }
      namespaceSelector = {
        matchNames = ["kgateway-system"]
      }
      endpoints = [
        {
          port     = "metrics"
          interval = "15s"
        }
      ]
    }
  ]

  prometheus_pod_monitors = [
    {
      name = "ndla-kgateway-proxy-pod-monitor"
      selector = {
        matchLabels = {
          "app.kubernetes.io/component" = "proxy"
        }
      }
      namespaceSelector = {
        matchNames = ["kgateway-system"]
      }
      podMetricsEndpoints = [
        {
          port     = "http-monitoring"
          interval = "15s"
        }
      ]
    }
  ]

  prometheus_values = {
    prometheusSpec = {
      retention = "90d"
      affinity  = local.monitoring_affinity

      enableRemoteWriteReceiver = true
      enableFeatures            = ["exemplar-storage"]

      storageSpec = local.is_aws ? {
        volumeClaimTemplate = {
          spec = {
            storageNameClass = "gp3"
            resources = {
              requests = {
                storage = "200Gi"
              }
            }
            selector = {
              matchLabels = {
                "app.kubernetes.io/name" = "prometheus"
              }
            }
          }
        }
      } : {}
    }
    additionalServiceMonitors = local.prometheus_service_monitors
    additionalPodMonitors     = local.prometheus_pod_monitors
  }

  grafana_database_ini = local.is_aws ? {
    type     = "postgres"
    host     = local.environment.grafana-database-details.host
    name     = local.environment.grafana-database-details.database
    user     = local.environment.grafana-database-details.user
    ssl_mode = "require"
  } : null

  grafana_values = {
    serviceAccount = {
      name = "grafana"
    }
    plugins = ["yesoreyeram-infinity-datasource"]
    sidecar = {
      datasources = {
        enabled = true
        exemplarTraceIdDestinations = {
          datasourceUid    = "tempo"
          traceIdLabelName = "trace_id"
        }
      }
      notifiers = { enabled = true }
      alerts    = { enabled = true }
    }
    adminPassword = data.onepassword_item.grafana_password.password
    envFromSecret = local.is_aws ? kubernetes_secret.grafana-database[0].metadata[0].name : ""
    "grafana.ini" = merge(
      {
        server = {
          domain   = local.grafana_domain
          root_url = "https://${local.grafana_domain}"
        }
      },
      local.grafana_database_ini == null ? {} : { database = local.grafana_database_ini }
    )
    persistence = {
      enabled = false
    }
  }

  monitoring_stack_values = {
    crds = {
      upgradeJob = {
        enabled        = true
        forceConflicts = true
      }
    }
    prometheus = local.prometheus_values
    grafana    = local.grafana_values
  }
}

data "onepassword_item" "grafana_password" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "Grafana"
}
