resource "kubernetes_config_map" "mcp_server_config" {
  count = var.enable_mcp_server ? 1 : 0
  metadata {
    name      = "mcp-server-config"
    namespace = "default"
    labels = {
      component = local.component_names.mcp_server
      name      = local.component_names.mcp_server
    }
  }

  data = {
    ALLOWED_HOSTS = local.host_helpers.api_gateway
    NDLA_URL      = "https://${local.host_helpers.tld}"
  }
}

module "deployment_mcp_server" {
  source                 = "./deployment"
  count                  = var.enable_mcp_server ? local.deployment_count : 0
  env_name               = var.env_name
  instrumentation_inject = "sdk"

  name      = local.component_names.mcp_server
  component = local.component_names.mcp_server
  image     = local.component_images[local.component_names.mcp_server]
  resources = local.kubernetes_resources[local.component_names.mcp_server]

  ports = [
    {
      name           = "http"
      container_port = 4100
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.mcp_server_config[0].metadata[0].name,
  ]

  env = [
    // This cannot be set in ConfigMap, or else the OTEL operator will override the value.
    {
      name  = "NODE_OPTIONS"
      value = "--max-old-space-size-percentage=75"
    },
  ]
}

resource "kubernetes_service_v1" "mcp_server" {
  count = var.enable_mcp_server ? local.deployment_service_count : 0
  metadata {
    name      = local.component_names.mcp_server
    namespace = "default"
    labels = {
      component          = local.component_names.mcp_server
      name               = local.component_names.mcp_server
      prometheus-enabled = "true"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = local.component_names.mcp_server
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}
