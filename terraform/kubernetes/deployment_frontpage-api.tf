module "deployment_frontpage_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name      = local.component_names.frontpage_api
  component = local.component_names.frontpage_api
  image     = local.component_images[local.component_names.frontpage_api]
  resources = local.kubernetes_resources[local.component_names.frontpage_api]

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
  ]

  env_from_secrets = [
    "common-video-secrets",
    "frontpage-api-database",
    "frontpage-api-matomo-secrets"
  ]
}

resource "kubernetes_service_v1" "frontpage_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.frontpage_api
    namespace = "default"
    labels = {
      component          = local.component_names.frontpage_api
      name               = local.component_names.frontpage_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.frontpage_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
