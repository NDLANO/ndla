module "kgateway" {
  source               = "./kgateway"
  count                = 1
  gateway              = var.kgateway
  host_helpers         = local.host_helpers
  env_name             = var.env_name
  enable_matomo        = var.enable_matomo
  enable_edlib         = var.enable_edlib
  enable_mcp_server    = var.enable_mcp_server
  environment          = local.environment
  monitoring_namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
}
