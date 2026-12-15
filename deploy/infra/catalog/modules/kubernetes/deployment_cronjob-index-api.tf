locals {
  cronjob_index_api_jobs = {
    "article-api"      = "ARTICLE_API_HOST"
    "audio-api"        = "AUDIO_API_HOST"
    "concept-api"      = "CONCEPT_API_HOST"
    "draft-api"        = "DRAFT_API_HOST"
    "image-api"        = "IMAGE_API_HOST"
    "learningpath-api" = "LEARNINGPATH_API_HOST"
  }

  index-api-image-tag = "0e31a05"
  index-api-image     = "${local.ecr_repository}/ndla/cronjob-index-api:${local.index-api-image-tag}"

}

resource "kubernetes_cron_job_v1" "cronjob_index_api" {
  for_each = local.cronjob_index_api_jobs

  metadata {
    name      = "index-${each.key}-job"
    namespace = "default"
    labels = {
      component = "cronjob-index-api"
      job       = each.key
    }
  }

  spec {
    schedule                      = "0 3 * * *"
    successful_jobs_history_limit = 1
    suspend                       = local.cronjob_suspend

    job_template {
      metadata {
        labels = {
          component = "cronjob-index-api"
          job       = each.key
        }
      }

      spec {
        template {
          metadata {
            labels = {
              component = "cronjob-index-api"
              job       = each.key
            }
            annotations = {
              "instrumentation.opentelemetry.io/inject-java" = "true"
            }
          }

          spec {
            restart_policy = "Never"

            container {
              name  = "cronjob-index-api"
              image = local.index-api-image

              env_from {
                config_map_ref {
                  name = "common"
                }
              }

              env_from {
                secret_ref {
                  name = "cronjob-index-search-api-secrets"
                }
              }

              env {
                name  = "OTEL_SERVICE_NAME"
                value = "index-${each.key}-job"
              }

              env {
                name  = "API_HOST_VARIABLE"
                value = each.value
              }

              env {
                name  = "COMPONENT_NAME"
                value = each.key
              }
            }
          }
        }
      }
    }
  }
}
