module "deployment_article_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "article-api"
  component = "article-api"
  image     = local.component_images["article-api"]
  resources = local.kubernetes_resources["article-api"]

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
    name      = "article-api"
    namespace = "default"
    labels = {
      component          = "article-api"
      name               = "article-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "article-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
