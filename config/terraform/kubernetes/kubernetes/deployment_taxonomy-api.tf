resource "kubernetes_config_map" "taxonomy_api_runtime" {
  metadata {
    name      = "taxonomy-api-config-runtime"
    namespace = "default"
    labels = {
      component = "taxonomy-api"
      name      = "taxonomy-api"
    }
  }

  data = {
    SERVICE = "ndla-taxonomy-${var.env_name}"
  }
}

resource "kubernetes_deployment_v1" "taxonomy_api" {
  count = local.deployment_count
  metadata {
    name      = "taxonomy-api"
    namespace = "default"
    labels = {
      component = "taxonomy-api"
      name      = "taxonomy-api"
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
        name = "taxonomy-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "taxonomy-api"
          name      = "taxonomy-api"
        }
      }

      spec {
        container {
          name  = "taxonomy-api"
          image = local.component_images["taxonomy-api"]

          lifecycle {
            pre_stop {
              exec {
                command = ["sleep", "10"]
              }
            }
          }

          port {
            name           = "http"
            container_port = 5000
          }

          port {
            name           = "management"
            container_port = 5001
          }

          resources {
            limits   = local.kubernetes_resources["taxonomy-api"].limits
            requests = local.kubernetes_resources["taxonomy-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.taxonomy_api_runtime.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "taxonomy-api-config"
            }
          }

          env_from {
            secret_ref {
              name = "taxonomy-api-secrets"
            }
          }

          env {
            name  = "HEAPSPACE_MAX"
            value = "4G"
          }

          env {
            name = "SPRING_DATASOURCE_USERNAME"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_USER_NAME"
              }
            }
          }

          env {
            name  = "SPRING_PROFILES_ACTIVE"
            value = "auth"
          }

          env {
            name = "SPRING_DATASOURCE_PASSWORD"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_PASSWORD"
              }
            }
          }

          env {
            name = "SPRING_DATASOURCE_HIKARI_SCHEMA"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_SCHEMA"
              }
            }
          }

          env {
            name = "META_SERVER"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_SERVER"
              }
            }
          }

          env {
            name = "META_PORT"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_PORT"
              }
            }
          }

          env {
            name = "META_RESOURCE"

            value_from {
              secret_key_ref {
                name = "taxonomy-api-database"
                key  = "META_RESOURCE"
              }
            }
          }

          env {
            name  = "SPRING_DATASOURCE_URL"
            value = "jdbc:postgresql://$(META_SERVER):$(META_PORT)/$(META_RESOURCE)"
          }

          startup_probe {
            http_get {
              path = "/actuator/health/liveness"
              port = 5001
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/actuator/health/liveness"
              port = 5001
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/actuator/health/readiness"
              port = 5001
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

resource "kubernetes_service_v1" "taxonomy_api" {
  count = local.deployment_service_count
  metadata {
    name      = "taxonomy-api"
    namespace = "default"
    labels = {
      component = "taxonomy-api"
      name      = "taxonomy-api"
    }
  }

  spec {
    selector = {
      component = "taxonomy-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 5000
    }

    port {
      name        = "management"
      port        = 5001
      target_port = 5001
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "taxonomy_api" {
  metadata {
    name      = "taxonomy-api"
    namespace = "default"
    labels = {
      name = "taxonomy-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "taxonomy-api"
      }
    }
  }
}
