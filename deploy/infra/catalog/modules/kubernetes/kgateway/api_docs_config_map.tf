locals {
  openapi_endpoints = [
    for name, cfg in local.kgateway_services : {
      name  = try(cfg.service_name, name)
      paths = [for p in cfg.paths : "${p}/api-docs"]
    }
    if try(cfg.openapi, false) == true
  ]
}

resource "kubernetes_config_map_v1" "openapi-endpoints" {
  metadata {
    name      = "api-docs-openapi-endpoints"
    namespace = local.service_namespace
  }

  data = {
    OPENAPI_ENDPOINTS = jsonencode(local.openapi_endpoints)
  }
}
