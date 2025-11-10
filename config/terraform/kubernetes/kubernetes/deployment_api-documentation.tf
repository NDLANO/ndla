resource "kubernetes_config_map" "api_documentation_config" {
  metadata {
    name      = "api-documentation-config"
    namespace = "default"
    labels = {
      component = "api-documentation"
      name      = "api-documentation"
    }
  }

  data = {
    API_DOCUMENTATION_PORT = "3000"
    NDLA_API_URL           = "https://kong-gateway-admin.kong.svc.cluster.local:8444"
  }
}

module "deployment_api_documentation" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "api-documentation"
  component = "api-documentation"
  replicas  = 1
  image     = local.component_images["api-documentation"]
  resources = local.kubernetes_resources["api-documentation"]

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
    name      = "api-documentation"
    namespace = "default"
    labels = {
      component = "api-documentation"
      name      = "api-documentation"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "api-documentation"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "api-doc"
    }
  }
}
