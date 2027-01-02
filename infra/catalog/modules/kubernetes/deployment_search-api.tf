resource "kubernetes_config_map" "search_api_config" {
  metadata {
    name      = "search-api-config"
    namespace = "default"
    labels = {
      component = local.component_names.search_api
      name      = local.component_names.search_api
    }
  }

  data = {
    SEARCH_INDEX_SHARDS               = "1"
    SEARCH_INDEX_REPLICAS             = var.env_name == "prod" ? "4" : "1"
    SEARCH_INDEX_AUTO_EXPAND_REPLICAS = "1-all"
  }
}

module "deployment_search_api" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? 0 : local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.search_api
  component = local.component_names.search_api
  image     = local.component_images[local.component_names.search_api]
  resources = local.kubernetes_resources[local.component_names.search_api]

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "shared-search",
    kubernetes_config_map.search_api_config.metadata[0].name,
    "backend-valkey-config",
  ]

  env_from_secrets = [
    "search-api-secrets",
  ]
}

resource "kubernetes_service_v1" "search_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.search_api
    namespace = "default"
    labels = {
      component          = local.component_names.search_api
      name               = local.component_names.search_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = var.enable_monolith ? local.monolith_component : local.component_names.search_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = var.enable_monolith ? tostring(local.monolith_ports[local.component_names.search_api]) : "http"
    }
  }
}


resource "kubernetes_cron_job_v1" "search_api_index" {
  count = local.cronjob_count

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].job_template[0].spec[0].template[0].spec[0].container[0].image,
      spec[0].job_template[0].spec[0].template[0].metadata[0].annotations
    ]
  }

  metadata {
    name      = "search-api-index-job"
    namespace = "default"
    labels = {
      component = local.component_names.search_api
      name      = "search-api-index-job"
    }
  }

  spec {
    schedule                      = "0 4 * * *"
    successful_jobs_history_limit = 1
    suspend                       = local.cronjob_suspend

    job_template {
      metadata {
        labels = {
          component = local.component_names.search_api
        }
      }

      spec {
        template {
          metadata {
            labels = {
              component = local.component_names.search_api
            }
            annotations = {
              "instrumentation.opentelemetry.io/inject-java" = "true"
            }
          }

          spec {
            restart_policy = "Never"


            container {
              name  = "search-api-index-job"
              image = local.component_images[local.component_names.search_api]
              dynamic "resources" {
                for_each = local.kubernetes_resources[local.component_names.search_api].requests == null ? [] : [local.kubernetes_resources[local.component_names.search_api]]
                content {
                  limits = {
                    memory = "14G"
                  }
                  requests = {
                    cpu = resources.value.requests.cpu
                  }
                }
              }

              env_from {
                config_map_ref {
                  name = "common"
                }
              }

              env_from {
                config_map_ref {
                  name = kubernetes_config_map_v1.common_java_opts.metadata[0].name
                }
              }

              env_from {
                config_map_ref {
                  name = "shared-search"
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
                name  = "OTEL_SERVICE_NAME"
                value = "search-api-index-job"
              }

              env {
                name  = "STANDALONE_INDEXING_ENABLED"
                value = "true"
              }

              env {
                name  = "SLACK_ERROR_ENABLED"
                value = "true"
              }
            }
          }
        }
      }
    }
  }
}
