module "secrets" {
  source                 = "./secrets"
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
  env_name               = var.env_name
  enable_edlib           = var.enable_edlib
  edlib_data             = try(local.environment.edlib-data, null)
}
