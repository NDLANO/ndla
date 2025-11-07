resource "kubernetes_config_map" "image_api_runtime" {
  metadata {
    name      = "image-api-config-runtime"
    namespace = "default"
    labels = {
      component = "image-api"
      name      = "image-api"
    }
  }

  data = {
    JAVA_OPTS = "-Xmx12G"
  }
}

resource "kubernetes_deployment_v1" "image_api" {
  count = local.deployment_count
  metadata {
    name      = "image-api"
    namespace = "default"
    labels = {
      component = "image-api"
      name      = "image-api"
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
        name = "image-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "image-api"
          name      = "image-api"
        }
      }

      spec {
        container {
          name  = "image-api"
          image = local.component_images["image-api"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["image-api"].limits
            requests = local.kubernetes_resources["image-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = "image-api-config"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.image_api_runtime.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "image-api-search"
            }
          }

          env_from {
            secret_ref {
              name = "image-api-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "image-api-database"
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

resource "kubernetes_deployment_v1" "image_api_raw" {
  count = local.deployment_count
  metadata {
    name      = "image-api-raw"
    namespace = "default"
    labels = {
      component = "image-api"
      name      = "image-api-raw"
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
        name = "image-api-raw"
      }
    }

    template {
      metadata {
        labels = {
          component = "image-api"
          name      = "image-api-raw"
        }
      }

      spec {
        container {
          name  = "image-api-raw"
          image = local.component_images["image-api"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["image-api-raw"].limits
            requests = local.kubernetes_resources["image-api-raw"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = "image-api-config"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.image_api_runtime.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "image-api-search"
            }
          }

          env_from {
            secret_ref {
              name = "image-api-secrets"
            }
          }

          env_from {
            secret_ref {
              name = "image-api-database"
            }
          }

          liveness_probe {
            http_get {
              path = "/health/liveness"
              port = 80
            }
            initial_delay_seconds = 600
            failure_threshold     = 4
            period_seconds        = 30
            timeout_seconds       = 3
          }

          readiness_probe {
            http_get {
              path = "/health/readiness"
              port = 80
            }
            initial_delay_seconds = 10
            success_threshold     = 2
            failure_threshold     = 1
            period_seconds        = 5
            timeout_seconds       = 3
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "image_api" {
  count = local.deployment_service_count
  metadata {
    name      = "image-api"
    namespace = "default"
    labels = {
      component          = "image-api"
      name               = "image-api"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      component = "image-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_service_v1" "image_api_raw" {
  count = local.deployment_service_count
  metadata {
    name      = "image-api-raw"
    namespace = "default"
    labels = {
      component          = "image-api"
      name               = "image-api-raw"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      name = "image-api-raw"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "image_api" {
  metadata {
    name      = "image-api"
    namespace = "default"
    labels = {
      name = "image-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "image-api"
      }
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "image_api_raw" {
  metadata {
    name      = "image-api-raw"
    namespace = "default"
    labels = {
      name = "image-api-raw"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "image-api-raw"
      }
    }
  }
}
