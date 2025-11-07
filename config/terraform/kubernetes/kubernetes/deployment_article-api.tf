resource "kubernetes_deployment_v1" "article_api" {
  count = local.deployment_count
  metadata {
    name      = "article-api"
    namespace = "default"
    labels = {
      component = "article-api"
      name      = "article-api"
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
        name = "article-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "article-api"
          name      = "article-api"
        }
      }

      spec {
        container {
          name  = "article-api"
          image = local.component_images["article-api"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["article-api"].limits
            requests = local.kubernetes_resources["article-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = "article-api-config"
            }
          }

          env_from {
            config_map_ref {
              name = "article-api-search"
            }
          }

          env_from {
            config_map_ref {
              name = "backend-redis-config"
            }
          }

          env_from {
            secret_ref {
              name = "common-video-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "article-api-database"
            }
          }

          env_from {
            secret_ref {
              name = "article-api-secrets"
            }
          }

          env {
            name  = "JAVA_OPTS"
            value = "-Xmx5G"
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

resource "kubernetes_service_v1" "article_api" {
  count = local.deployment_service_count
  metadata {
    name      = "article-api"
    namespace = "default"
    labels = {
      component          = "article-api"
      name               = "article-api"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      component = "article-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "article_api" {
  metadata {
    name      = "article-api"
    namespace = "default"
    labels = {
      name = "article-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "article-api"
      }
    }
  }
}
