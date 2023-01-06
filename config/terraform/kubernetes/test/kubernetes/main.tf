module "kubernetes" {
  source     = "../../kubernetes"
  env_name   = local.env_name

  enable_matomo     = true
  new_elasticsearch = var.new_elasticsearch
}