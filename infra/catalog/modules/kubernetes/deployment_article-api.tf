module "deployment_article_api" {
  source                 = "./deployment"
  count                  = local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.article_api
  component = local.component_names.article_api
  image     = local.component_images[local.component_names.article_api]
  resources = local.kubernetes_resources[local.component_names.article_api]

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "article-api-config",
    "shared-search",
    "backend-valkey-config",
  ]

  env_from_secrets = [
    "common-video-secrets",
    "article-api-database",
    "article-api-secrets",
  ]

  standalone_cronjobs = {
    index = local.index_cronjob
  }
}

resource "kubernetes_service_v1" "article_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.article_api
    namespace = "default"
    labels = {
      component          = local.component_names.article_api
      name               = local.component_names.article_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.article_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
