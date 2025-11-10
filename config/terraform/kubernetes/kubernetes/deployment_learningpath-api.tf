module "deployment_learningpath_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "learningpath-api"
  component = "learningpath-api"
  image     = local.component_images["learningpath-api"]
  resources = local.kubernetes_resources["learningpath-api"]

  env_from_config_maps = [
    "common",
    "learningpath-api-search",
    "backend-redis-config",
  ]

  env_from_secrets = [
    "learningpath-api-secrets",
    "learningpath-api-database",
  ]
}

resource "kubernetes_service_v1" "learningpath_api" {
  count = local.deployment_service_count
  metadata {
    name      = "learningpath-api"
    namespace = "default"
    labels = {
      component          = "learningpath-api"
      name               = "learningpath-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "learningpath-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
