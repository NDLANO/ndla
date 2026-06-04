locals {
  cronjob_frontpage_top_pages_labels = {
    component  = "cronjob-frontpage-top-pages"
    job        = "cronjob-frontpage-top-pages"
    relates_to = "frontpage-api"
  }
}

resource "kubernetes_cron_job_v1" "cronjob_frontpage_top_pages" {
  count = local.cronjob_count

  metadata {
    name      = "cronjob-frontpage-top-pages"
    namespace = "default"
    labels    = local.cronjob_frontpage_top_pages_labels
  }

  spec {
    schedule                      = "0 2 * * 1"
    successful_jobs_history_limit = 1

    job_template {
      metadata {
        labels = local.cronjob_frontpage_top_pages_labels
      }

      spec {
        template {
          metadata {
            labels = local.cronjob_frontpage_top_pages_labels
          }

          spec {
            restart_policy = "Never"
            container {
              name  = "curl"
              image = "curlimages/curl:latest"
              args  = ["-X", "POST", "http://frontpage-api.default.svc.cluster.local/intern/matomo/popular-articles"]
            }
          }
        }
      }
    }
  }
}