module "deployment_audio_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "audio-api"
  component = "audio-api"
  image     = local.component_images["audio-api"]
  resources = local.kubernetes_resources["audio-api"]

  env_from_config_maps = [
    "common",
    "audio-api-search",
    "audio-api-config",
  ]

  env_from_secrets = [
    "audio-api-secrets",
    "audio-api-database",
  ]
}

resource "kubernetes_service_v1" "audio_api" {
  count = local.deployment_service_count
  metadata {
    name      = "audio-api"
    namespace = "default"
    labels = {
      component          = "audio-api"
      name               = "audio-api"
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "audio-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
