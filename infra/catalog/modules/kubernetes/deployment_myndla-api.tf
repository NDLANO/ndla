module "deployment_myndla_api" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? 0 : local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.myndla_api
  component = local.component_names.myndla_api
  image     = local.component_images[local.component_names.myndla_api]
  resources = local.kubernetes_resources[local.component_names.myndla_api]

  create_service_account = true
  service_account_name   = local.component_names.myndla_api

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "backend-valkey-config",
  ]

  env_from_secrets = [
    "myndla-api-database",
  ]
}

resource "kubernetes_service_v1" "myndla_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.myndla_api
    namespace = "default"
    labels = {
      component          = local.component_names.myndla_api
      name               = local.component_names.myndla_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = var.enable_monolith ? local.monolith_component : local.component_names.myndla_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = var.enable_monolith ? tostring(local.monolith_ports[local.component_names.myndla_api]) : "http"
    }
  }
}

locals {
  myndla_api_cronjob_labels = {
    component  = "cronjob-myndla-api-inactive-users"
    job        = "myndla-api-inactive-users-cronjob"
    relates_to = "myndla-api"
  }
}

resource "kubernetes_cron_job_v1" "inactive_users_cronjob" {
  metadata {
    name      = "inactive-users-cleanup"
    namespace = "default"
    labels    = local.myndla_api_cronjob_labels
  }

  spec {
    schedule                      = "0 3 * * *"
    successful_jobs_history_limit = 1

    job_template {
      metadata {
        labels = local.myndla_api_cronjob_labels
      }

      spec {
        template {
          metadata {
            labels = local.myndla_api_cronjob_labels
          }

          spec {
            restart_policy = "Never"
            container {
              name  = "curl"
              image = "curlimages/curl:latest@sha256:7e4453d5b75226300a567e6b7b865d8c0da503d1550bbf5cd57849d69c8d9d4c"
              args  = ["-X", "POST", "http://myndla-api.default.svc.cluster.local/intern/cleanup-inactive-users"]
            }
          }
        }
      }
    }
    suspend = false
  }
}
