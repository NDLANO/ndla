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
          }

          spec {
            restart_policy = "Never"

            container {
              name  = "cronjob-sitemap"
              image = local.component_images["cronjob-sitemap"]

              env_from {
                config_map_ref {
                  name = "common"
                }
              }

              env {
                name  = "ENVIRONMENT"
                value = var.env_name
              }
            }
          }
        }
      }
    }
  }
}
