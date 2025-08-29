locals {
  env_name = "staging"
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  max_additional_cluster_nodes = 0

  enable_bookstack  = false
  enable_matomo     = false
  new_elasticsearch = var.new_elasticsearch
}
