module "deployment_frontpage_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "frontpage-api"
  component = "frontpage-api"
  image     = local.component_images["frontpage-api"]
  resources = local.kubernetes_resources["frontpage-api"]

  env_from_config_maps = [
    "common",
  ]

  env_from_secrets = [
    "common-video-secrets",
    "frontpage-api-database",
  ]
}

resource "kubernetes_service_v1" "frontpage_api" {
  count = local.deployment_service_count
  metadata {
    name      = "frontpage-api"
    namespace = "default"
    labels = {
      component          = "frontpage-api"
      name               = "frontpage-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "frontpage-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
