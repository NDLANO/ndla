locals {
  env_name = "staging"
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  enable_bookstack  = false
  enable_matomo     = false
  new_elasticsearch = var.new_elasticsearch

  old_ingress_chart  = true
  disable_tf_ingress = true
}
