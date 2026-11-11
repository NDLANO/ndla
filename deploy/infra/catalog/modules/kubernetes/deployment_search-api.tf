resource "kubernetes_config_map" "search_api_config" {
  metadata {
    name      = "search-api-config-runtime"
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
  count                  = local.deployment_count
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

  standalone_cronjobs = {
    index = merge(local.index_cronjob, {
      schedule = "0 4 * * *"
      # TODO: Remove when search-api supporting `STANDALONE_JOB` is deployed to all environments
      env = concat(local.index_cronjob.env, [
        {
          name  = "STANDALONE_INDEXING_ENABLED"
          value = "true"
        },
      ])
      resources = local.kubernetes_resources[local.component_names.search_api].requests == null ? null : {
        limits = {
          memory = "14G"
        }
        requests = {
          cpu = local.kubernetes_resources[local.component_names.search_api].requests.cpu
        }
      }
    })
  }
}

moved {
  from = kubernetes_cron_job_v1.search_api_index[0]
  to   = module.deployment_search_api[0].kubernetes_cron_job_v1.standalone["index"]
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
      component = local.component_names.search_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
