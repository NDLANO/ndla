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
        matchNames = ["default", "kong"]
      }
      endpoints = [
        {
          port     = "http"
          interval = "15s"
        }
      ]
    }
  ]

  prometheus_values = {
    prometheusSpec = {
      retention = "90d"
      affinity  = local.monitoring_affinity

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
  }

  grafana_values = {
    serviceAccount = {
      name = "grafana"
    }
    plugins = ["yesoreyeram-infinity-datasource"]
    sidecar = {
      datasources = { enabled = true }
      notifiers   = { enabled = true }
      alerts      = { enabled = true }
    }
    affinity      = local.monitoring_affinity
    adminPassword = data.onepassword_item.grafana_password.password
    "grafana.ini" = {
      server = {
        domain   = local.grafana_domain
        root_url = "https://${local.grafana_domain}"
      }
    }
    persistence = local.is_aws ? {
      enabled       = "true"
      existingClaim = kubernetes_persistent_volume_claim_v1.grafana_pvc.0.metadata.0.name
      } : {
      enabled = "false"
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
