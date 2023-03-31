module "matomo" {
  source    = "./matomo"

  count     = var.enable_matomo && var.env_name == "prod" ? 1 : 0
  env_name  = var.env_name

}
