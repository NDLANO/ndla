module "deployment_draft_api" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name                   = local.component_names.draft_api
  component              = local.component_names.draft_api
  image                  = local.component_images[local.component_names.draft_api]
  resources              = local.kubernetes_resources[local.component_names.draft_api]
  create_service_account = true
  service_account_name   = local.component_names.draft_api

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
    name      = local.component_names.draft_api
    namespace = "default"
    labels = {
      component          = local.component_names.draft_api
      name               = local.component_names.draft_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.draft_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
