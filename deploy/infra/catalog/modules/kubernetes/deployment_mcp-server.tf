resource "kubernetes_config_map" "mcp_server_config" {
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
  count                  = local.deployment_count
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
    kubernetes_config_map.mcp_server_config.metadata[0].name,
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
  count = local.deployment_service_count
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
