module "matomo" {
  source = "./matomo"

  count    = var.enable_matomo ? 1 : 0
  env_name = var.env_name

  repositories           = local.helm_repositories
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
}
