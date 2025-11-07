resource "kubernetes_config_map" "search_api_config" {
  metadata {
    name      = "search-api-config-runtime"
    namespace = "default"
    labels = {
      component = "search-api"
      name      = "search-api"
    }
  }

  data = {
    SEARCH_INDEX_SHARDS   = "1"
    SEARCH_INDEX_REPLICAS = "4"
    JAVA_OPTS             = "-Xmx6G"
  }
}

resource "kubernetes_deployment_v1" "search_api" {
  count = local.deployment_count
  metadata {
    name      = "search-api"
    namespace = "default"
    labels = {
      component = "search-api"
      name      = "search-api"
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
        name = "search-api"
      }
    }

    template {
      metadata {
        labels = {
          component = "search-api"
          name      = "search-api"
        }
      }

      spec {
        container {
          name  = "search-api"
          image = local.component_images["search-api"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["search-api"].limits
            requests = local.kubernetes_resources["search-api"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            config_map_ref {
              name = "search-api-search"
            }
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.search_api_config.metadata[0].name
            }
          }

          env_from {
            config_map_ref {
              name = "backend-redis-config"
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

resource "kubernetes_service_v1" "search_api" {
  count = local.deployment_service_count
  metadata {
    name      = "search-api"
    namespace = "default"
    labels = {
      component          = "search-api"
      name               = "search-api"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      component = "search-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "search_api" {
  metadata {
    name      = "search-api"
    namespace = "default"
    labels = {
      name = "search-api"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "search-api"
      }
    }
  }
}

resource "kubernetes_cron_job_v1" "search_api_index" {
  count = local.cronjob_count
  metadata {
    name      = "search-api-index-job"
    namespace = "default"
    labels = {
      component = "search-api"
      name      = "search-api-index-job"
    }
  }

  spec {
    schedule                      = "0 4 * * *"
    successful_jobs_history_limit = 1

    job_template {
      metadata {
        labels = {
          component = "search-api"
        }
      }

      spec {
        template {
          metadata {
            labels = {
              component = "search-api"
            }
          }

          spec {
            restart_policy = "Never"

            container {
              name  = "search-api-index-job"
              image = local.component_images["search-api"]

              env_from {
                config_map_ref {
                  name = "common"
                }
              }

              env_from {
                config_map_ref {
                  name = "search-api-search"
                }
              }

              env_from {
                config_map_ref {
                  name = kubernetes_config_map.search_api_config.metadata[0].name
                }
              }

              env_from {
                secret_ref {
                  name = "cronjob-index-search-api-secrets"
                }
              }

              env {
                name  = "STANDALONE_INDEXING_ENABLED"
                value = "true"
              }

              env {
                name  = "SLACK_ERROR_ENABLED"
                value = "true"
              }

              env {
                name  = "JAVA_OPTS"
                value = "-Xmx12G"
              }
            }
          }
        }
      }
    }
  }
}
