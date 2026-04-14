module "deployment_draft_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name                   = local.component_names.draft_api
  component              = local.component_names.draft_api
  image                  = local.component_images[local.component_names.draft_api]
  resources              = local.kubernetes_resources[local.component_names.draft_api]
  create_service_account = true
  service_account_name   = local.component_names.draft_api

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "draft-api-config",
    "draft-api-search",
  ]

  env_from_secrets = [
    "common-video-secrets",
    "draft-api-database",
    "draft-api-secrets",
  ]
}

resource "kubernetes_service_v1" "draft_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.draft_api
    namespace = "default"
    labels = {
      component          = local.component_names.draft_api
      name               = local.component_names.draft_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.draft_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

locals {
  draft_api_cronjob_labels = {
    component  = "cronjob-draft-api-refresh-views"
    job        = "draft-api-refresh-views-cronjob"
    relates_to = "draft-api"
  }
}

resource "kubernetes_cron_job_v1" "refresh_views_cronjob" {
  metadata {
    name      = "refresh-views"
    namespace = "default"
    labels    = local.draft_api_cronjob_labels
  }

  spec {
    schedule                      = "*/30 * * * *"
    successful_jobs_history_limit = 1

    job_template {
      metadata {
        labels = local.draft_api_cronjob_labels
      }

      spec {
        template {
          metadata {
            labels = local.draft_api_cronjob_labels
          }

          spec {
            restart_policy = "Never"
            container {
              name  = "curl"
              image = "curlimages/curl:latest"
              args  = ["-X", "POST", "http://draft-api.default.svc.cluster.local/intern/refreshViews"]
            }
          }
        }
      }
    }
  }
}
