module "nodebb" {
  source = "./nodebb"

  count                  = var.enable_nodebb ? 1 : 0
  env_name               = var.env_name
  environment            = local.environment
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
}
