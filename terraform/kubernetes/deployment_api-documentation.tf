resource "kubernetes_config_map" "api_documentation_config" {
  metadata {
    name      = "api-documentation-config"
    namespace = "default"
    labels = {
      component = local.component_names.api_documentation
      name      = local.component_names.api_documentation
    }
  }

  data = {
    API_DOCUMENTATION_PORT = "3000"
    NDLA_API_URL           = "https://kgateway-internal.kgateway-system.svc.cluster.local"
  }
}

module "deployment_api_documentation" {
  source   = "./deployment"
  count    = local.deployment_count
  env_name = var.env_name

  name      = local.component_names.api_documentation
  component = local.component_names.api_documentation
  image     = local.component_images[local.component_names.api_documentation]
  resources = local.kubernetes_resources[local.component_names.api_documentation]

  ports = [
    {
      name           = "api-doc"
      container_port = 3000
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.api_documentation_config.metadata[0].name,
    "api-docs-openapi-endpoints",
  ]

  env_from_secrets = [
    "api-documentation-secrets",
  ]

  startup_probe = {
    path = "/health"
    port = 3000
  }

  liveness_probe = {
    path = "/health"
    port = 3000
  }

  readiness_probe = {
    path = "/health"
    port = 3000
  }
}

resource "kubernetes_service_v1" "api_documentation" {
  count = local.deployment_service_count
  metadata {
    name      = local.component_names.api_documentation
    namespace = "default"
    labels = {
      component = local.component_names.api_documentation
      name      = local.component_names.api_documentation
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.api_documentation
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "api-doc"
    }
  }
}
