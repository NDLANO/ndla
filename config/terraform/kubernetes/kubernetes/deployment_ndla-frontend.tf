resource "kubernetes_config_map" "ndla_frontend_runtime" {
  metadata {
    name      = "ndla-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = "ndla-frontend"
      name      = "ndla-frontend"
    }
  }

  data = {
    NDLA_FRONTEND_PORT = "3000"
  }
}

resource "kubernetes_deployment_v1" "ndla_frontend" {
  count = local.deployment_count
  metadata {
    name      = "ndla-frontend"
    namespace = "default"
    labels = {
      component = "ndla-frontend"
      name      = "ndla-frontend"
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
        name = "ndla-frontend"
      }
    }

    template {
      metadata {
        labels = {
          component = "ndla-frontend"
          name      = "ndla-frontend"
        }
      }

      spec {
        container {
          name  = "ndla-frontend"
          image = local.component_images["ndla-frontend"]

          port {
            name           = "http"
            container_port = 3000
          }

          resources {
            limits   = local.kubernetes_resources["ndla-frontend"].limits
            requests = local.kubernetes_resources["ndla-frontend"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.ndla_frontend_runtime.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "ndla-frontend-config"
            }
          }

          env_from {
            secret_ref {
              name = "ndla-frontend-secrets"
            }
          }

          startup_probe {
            http_get {
              path = "/health/liveness"
              port = 3000
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/health/liveness"
              port = 3000
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/health/readiness"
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

resource "kubernetes_service_v1" "ndla_frontend" {
  count = local.deployment_service_count
  metadata {
    name      = "ndla-frontend"
    namespace = "default"
    labels = {
      component = "ndla-frontend"
      name      = "ndla-frontend"
    }
  }

  spec {
    selector = {
      component = "ndla-frontend"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "ndla_frontend" {
  metadata {
    name      = "ndla-frontend"
    namespace = "default"
    labels = {
      name = "ndla-frontend"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "ndla-frontend"
      }
    }
  }
}
