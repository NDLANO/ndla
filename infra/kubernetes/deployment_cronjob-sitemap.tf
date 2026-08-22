locals {
  sitemap-cronjob-image-tag = "b8dde3a"
  sitemap-cronjob-image     = "${local.ecr_repository}/ndla/cronjob-sitemap:${local.sitemap-cronjob-image-tag}"
}

data "onepassword_item" "onepassword-service-account" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "svc-320-NDLA"
}

resource "kubernetes_service_account_v1" "cronjob_sitemap" {
  metadata {
    name      = "cronjob-sitemap"
    namespace = "default"
  }
}

resource "kubernetes_cron_job_v1" "cronjob_sitemap" {
  count = local.cronjob_count
  metadata {
    name      = "cronjob-sitemap"
    namespace = "default"
    labels = {
      component   = "cronjob-sitemap"
      environment = var.env_name
    }
  }

  spec {
    schedule                      = "0 2 * * 1"
    successful_jobs_history_limit = 1
    suspend                       = local.cronjob_suspend

    job_template {
      metadata {
        labels = {
          component   = "cronjob-sitemap"
          environment = var.env_name
        }
      }

      spec {
        template {
          metadata {
            labels = {
              component   = "cronjob-sitemap"
              environment = var.env_name
            }
            annotations = {
              "instrumentation.opentelemetry.io/inject-java" = "true"
            }
          }

          spec {
            service_account_name = kubernetes_service_account_v1.cronjob_sitemap.metadata[0].name
            restart_policy       = "Never"

            container {
              name  = "cronjob-sitemap"
              image = local.sitemap-cronjob-image

              env_from {
                config_map_ref {
                  name = "common"
                }
              }

              env {
                name  = "OTEL_SERVICE_NAME"
                value = "cronjob-sitemap"
              }

              env {
                name  = "ENVIRONMENT"
                value = var.env_name
              }
              env {
                name  = "OP_SERVICE_ACCOUNT_TOKEN"
                value = data.onepassword_item.onepassword-service-account.credential
              }

              # Locally there is no node role to provide AWS credentials,
              # so we pass along credentials from the host machine.
              dynamic "env" {
                for_each = local.s3_aws_credentials_object
                content {
                  name  = env.key
                  value = env.value
                }
              }
            }
          }
        }
      }
    }
  }
}
