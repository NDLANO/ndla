module "secrets" {
  source                 = "./secrets"
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
  env_name               = var.env_name
}
