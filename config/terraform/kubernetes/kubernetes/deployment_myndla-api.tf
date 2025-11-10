module "deployment_myndla_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "myndla-api"
  component = "myndla-api"
  image     = local.component_images["myndla-api"]
  resources = local.kubernetes_resources["myndla-api"]

  env_from_config_maps = [
    "common",
    "backend-redis-config",
  ]

  env_from_secrets = [
    "myndla-api-database",
  ]
}

resource "kubernetes_service_v1" "myndla_api" {
  count = local.deployment_service_count
  metadata {
    name      = "myndla-api"
    namespace = "default"
    labels = {
      component          = "myndla-api"
      name               = "myndla-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "myndla-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
