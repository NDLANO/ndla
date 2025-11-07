resource "kubernetes_deployment_v1" "concept_api" {
  count = local.deployment_count
  metadata {
    name      = "concept-api"
    namespace = "default"
    labels = {
      component = "concept-api"
      name      = "concept-api"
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
        name = "concept-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "concept-api"
          name      = "concept-api"
        }
      }

      spec {
        container {
          name  = "concept-api"
          image = local.component_images["concept-api"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["concept-api"].limits
            requests = local.kubernetes_resources["concept-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = "concept-api-search"
            }
          }

          env_from {
            config_map_ref {
              name = "concept-api-config"
            }
          }

          env_from {
            secret_ref {
              name = "concept-api-database"
            }
          }

          startup_probe {
            http_get {
              path = "/health/liveness"
              port = 80
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/health/liveness"
              port = 80
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/health/readiness"
              port = 80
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

resource "kubernetes_service_v1" "concept_api" {
  count = local.deployment_service_count
  metadata {
    name      = "concept-api"
    namespace = "default"
    labels = {
      component          = "concept-api"
      name               = "concept-api"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      component = "concept-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "concept_api" {
  metadata {
    name      = "concept-api"
    namespace = "default"
    labels = {
      name = "concept-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "concept-api"
      }
    }
  }
}
