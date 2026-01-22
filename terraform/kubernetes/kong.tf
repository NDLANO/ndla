locals {
  kong_namespace = "kong"
}


module "kong" {
  source                 = "./kong"
  count                  = 1
  aws_count              = local.aws_count
  env_name               = var.env_name
  host_helpers           = local.host_helpers
  helm_repositories      = local.helm_repositories
  cert-manager           = helm_release.cert-manager
  kong_namespace         = local.kong_namespace
  cluster_issuer_name    = local.cluster_issuer_name
  enable_matomo          = var.enable_matomo
  fallback-environment   = var.fallback-environment
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
}
