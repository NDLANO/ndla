module "kubernetes" {
  source     = "../../kubernetes"
  env_name   = local.env_name

  new_elasticsearch = var.new_elasticsearch
}