module "deployment_frontpage_api" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? 0 : local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.frontpage_api
  component = local.component_names.frontpage_api
  image     = local.component_images[local.component_names.frontpage_api]
  resources = local.kubernetes_resources[local.component_names.frontpage_api]

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
  ]

  env_from_secrets = [
    "common-video-secrets",
    "frontpage-api-database",
    "frontpage-api-matomo-secrets"
  ]
}

resource "kubernetes_service_v1" "frontpage_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.frontpage_api
    namespace = "default"
    labels = {
      component          = local.component_names.frontpage_api
      name               = local.component_names.frontpage_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = var.enable_monolith ? local.monolith_component : local.component_names.frontpage_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = var.enable_monolith ? tostring(local.monolith_ports[local.component_names.frontpage_api]) : "http"
    }
  }
}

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
              image = "curlimages/curl:latest@sha256:7e4453d5b75226300a567e6b7b865d8c0da503d1550bbf5cd57849d69c8d9d4c"
              args  = ["-X", "POST", "http://frontpage-api.default.svc.cluster.local/intern/matomo/popular-articles"]
            }
          }
        }
      }
    }
  }
}
