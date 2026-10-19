module "kgateway" {
  source               = "./kgateway"
  count                = 1
  gateway_api          = kubectl_manifest.gateway_api
  aws_count            = local.aws_count
  env_name             = var.env_name
  host_helpers         = local.host_helpers
  cluster_issuer_name  = local.cluster_issuer_name
  enable_matomo        = var.enable_matomo
  enable_edlib         = var.enable_edlib
  environment          = local.environment
  monitoring_namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
}
