# Defines a config map to be used by api-documentation component to determine openapi endpoints

locals {
  openapi_endpoints = [for name, config in local.api_services : {
    name  = config.service_name
    paths = config.paths
  } if try(config.openapi, false) == true]

}

resource "kubernetes_config_map_v1" "openapi-endpoints" {
  count = var.enable_kgateway ? 0 : 1
  metadata {
    name      = "api-docs-openapi-endpoints"
    namespace = local.service_namespace
  }

  data = {
    OPENAPI_ENDPOINTS = jsonencode(local.openapi_endpoints)
  }
}
