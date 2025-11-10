module "deployment_draft_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "draft-api"
  component = "draft-api"
  image     = local.component_images["draft-api"]
  resources = local.kubernetes_resources["draft-api"]

  env_from_config_maps = [
    "common",
    "draft-api-config",
    "draft-api-search",
  ]

  env_from_secrets = [
    "common-video-secrets",
    "draft-api-database",
    "draft-api-secrets",
  ]

  env = [
    {
      name  = "JAVA_OPTS"
      value = "-Xmx5G"
    }
  ]
}

resource "kubernetes_service_v1" "draft_api" {
  count = local.deployment_service_count
  metadata {
    name      = "draft-api"
    namespace = "default"
    labels = {
      component          = "draft-api"
      name               = "draft-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "draft-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
