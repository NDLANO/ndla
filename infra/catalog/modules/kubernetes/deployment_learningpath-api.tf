module "deployment_learningpath_api" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? 0 : local.deployment_count
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.component_names.learningpath_api
  component = local.component_names.learningpath_api
  image     = local.component_images[local.component_names.learningpath_api]
  resources = local.kubernetes_resources[local.component_names.learningpath_api]

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "shared-search",
    "backend-valkey-config",
  ]

  env_from_secrets = [
    "learningpath-api-secrets",
    "learningpath-api-database",
  ]
}

resource "kubernetes_service_v1" "learningpath_api" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.learningpath_api
    namespace = "default"
    labels = {
      component          = local.component_names.learningpath_api
      name               = local.component_names.learningpath_api
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = var.enable_monolith ? local.monolith_component : local.component_names.learningpath_api
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = var.enable_monolith ? tostring(local.monolith_ports[local.component_names.learningpath_api]) : "http"
    }
  }
}
