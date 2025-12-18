module "deployment_article_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name      = local.component_names.article_api
  component = local.component_names.article_api
  image     = local.component_images[local.component_names.article_api]
  resources = local.kubernetes_resources[local.component_names.article_api]

  env_from_config_maps = [
    "common",
    "article-api-config",
    "article-api-search",
    "backend-redis-config",
  ]

  env_from_secrets = [
    "common-video-secrets",
    "article-api-database",
    "article-api-secrets",
  ]

  env = [
    {
      name  = "JAVA_OPTS"
      value = "-Xmx5G"
    }
  ]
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
