module "kong" {
  source                 = "./kong"
  count                  = var.env_name == "local" ? 0 : 1
  gateway_api            = kubectl_manifest.gateway_api
  aws_count              = local.aws_count
  env_name               = var.env_name
  host_helpers           = local.host_helpers
  helm_repositories      = local.helm_repositories
  cluster_issuer_name    = local.cluster_issuer_name
  enable_matomo          = var.enable_matomo
  fallback-environment   = var.fallback-environment
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
  enable_kgateway        = var.enable_kgateway
}
