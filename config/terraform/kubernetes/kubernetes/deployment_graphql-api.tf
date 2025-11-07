resource "kubernetes_config_map" "graphql_api_config" {
  metadata {
    name      = "graphql-api-config"
    namespace = "default"
    labels = {
      component = "graphql-api"
      name      = "graphql-api"
    }
  }

  data = {
    NODE_OPTIONS = "--max-old-space-size=1536"
  }
}

resource "kubernetes_deployment_v1" "graphql_api" {
  count = local.deployment_count
  metadata {
    name      = "graphql-api"
    namespace = "default"
    labels = {
      component = "graphql-api"
      name      = "graphql-api"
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

    selector {
      match_labels = {
        name = "graphql-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "graphql-api"
          name      = "graphql-api"
        }
      }

      spec {
        container {
          name  = "graphql-api"
          image = local.component_images["graphql-api"]

          port {
            name           = "http"
            container_port = 4000
          }

          resources {
            limits   = local.kubernetes_resources["graphql-api"].limits
            requests = local.kubernetes_resources["graphql-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.graphql_api_config.metadata[0].name
            }
          }

          env_from {
            secret_ref {
              name = "common-video-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "graphql-api-secrets"
            }
          }

          startup_probe {
            http_get {
              path = "/health/liveness"
              port = 4000
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/health/liveness"
              port = 4000
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/health/readiness"
              port = 4000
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

resource "kubernetes_service_v1" "graphql_api" {
  count = local.deployment_service_count
  metadata {
    name      = "graphql-api"
    namespace = "default"
    labels = {
      component = "graphql-api"
      name      = "graphql-api"
    }
  }

  spec {
    selector = {
      component = "graphql-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "graphql_api" {
  metadata {
    name      = "graphql-api"
    namespace = "default"
    labels = {
      name = "graphql-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "graphql-api"
      }
    }
  }
}
