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

module "deployment_search_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "search-api"
  component = "search-api"
  image     = local.component_images["search-api"]
  resources = local.kubernetes_resources["search-api"]

  env_from_config_maps = [
    "common",
    "search-api-search",
    kubernetes_config_map.search_api_config.metadata[0].name,
    "backend-redis-config",
  ]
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
    annotations = {
      "helm.sh/resource-policy" = "keep"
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
