resource "kubernetes_config_map" "api_documentation_config" {
  metadata {
    name      = "api-documentation-config"
    namespace = "default"
    labels = {
      component = "api-documentation"
      name      = "api-documentation"
    }
  }

  data = {
    API_DOCUMENTATION_PORT = "3000"
    NDLA_API_URL           = "https://kong-gateway-admin.kong.svc.cluster.local:8444"
  }
}

resource "kubernetes_deployment_v1" "api_documentation" {
  count = local.deployment_count
  metadata {
    name      = "api-documentation"
    namespace = "default"
    labels = {
      component = "api-documentation"
      name      = "api-documentation"
    }
  }

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].spec[0].container[0].image,
    ]
  }

  spec {
    revision_history_limit = 50
    replicas               = 1

    selector {
      match_labels = {
        name = "api-documentation"
      }
    }

    template {
      metadata {
        labels = {
          component = "api-documentation"
          name      = "api-documentation"
        }
      }

      spec {
        container {
          name  = "api-documentation"
          image = local.component_images["api-documentation"]

          port {
            name           = "api-doc"
            container_port = 3000
          }

          resources {
            limits   = local.kubernetes_resources["api-documentation"].limits
            requests = local.kubernetes_resources["api-documentation"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.api_documentation_config.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "api-docs-openapi-endpoints"
            }
          }

          env_from {
            secret_ref {
              name = "api-documentation-secrets"
            }
          }

          startup_probe {
            http_get {
              path = "/health"
              port = 3000
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/health"
              port = 3000
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/health"
              port = 3000
            }
            success_threshold = 2
            failure_threshold = 1
            period_seconds    = 5
            timeout_seconds   = 5
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "api_documentation" {
  count = local.deployment_service_count
  metadata {
    name      = "api-documentation"
    namespace = "default"
    labels = {
      component = "api-documentation"
      name      = "api-documentation"
    }
  }

  spec {
    selector = {
      component = "api-documentation"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "api-doc"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "api_documentation" {
  metadata {
    name      = "api-documentation"
    namespace = "default"
    labels = {
      name = "api-documentation"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "api-documentation"
      }
    }
  }
}
