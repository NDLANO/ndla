resource "kubernetes_config_map" "editorial_frontend_runtime" {
  metadata {
    name      = "editorial-frontend-config-runtime"
    namespace = "default"
    labels = {
      component = "editorial-frontend"
      name      = "editorial-frontend"
    }
  }

  data = {
    EDITORIAL_FRONTEND_PORT = "3000"
  }
}

resource "kubernetes_deployment_v1" "editorial_frontend" {
  count = local.deployment_count
  metadata {
    name      = "editorial-frontend"
    namespace = "default"
    labels = {
      component = "editorial-frontend"
      name      = "editorial-frontend"
    }
  }

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].spec[0].container[0].image,
    ]
  }

  spec {
    replicas               = 1
    revision_history_limit = 50

    selector {
      match_labels = {
        name = "editorial-frontend"
      }
    }

    template {
      metadata {
        labels = {
          component = "editorial-frontend"
          name      = "editorial-frontend"
        }
      }

      spec {
        container {
          name  = "editorial-frontend"
          image = local.component_images["editorial-frontend"]

          port {
            name           = "http"
            container_port = 3000
          }

          resources {
            limits   = local.kubernetes_resources["editorial-frontend"].limits
            requests = local.kubernetes_resources["editorial-frontend"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.editorial_frontend_runtime.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "editorial-frontend-config"
            }
          }

          env_from {
            secret_ref {
              name = "common-frontend-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "common-video-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "editorial-frontend-secrets"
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

resource "kubernetes_service_v1" "editorial_frontend" {
  count = local.deployment_service_count
  metadata {
    name      = "editorial-frontend"
    namespace = "default"
    labels = {
      component = "editorial-frontend"
      name      = "editorial-frontend"
    }
  }

  spec {
    selector = {
      component = "editorial-frontend"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 3000
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "editorial_frontend" {
  metadata {
    name      = "editorial-frontend"
    namespace = "default"
    labels = {
      name = "editorial-frontend"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "editorial-frontend"
      }
    }
  }
}
