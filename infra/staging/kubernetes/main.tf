locals {
  account_id = "360689109834"
  env_name   = "staging"
  default_tags = {
    Environment = "staging"
    Terraform   = "true"
  }
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  max_cluster_nodes = 20

  enable_bookstack = false
  enable_matomo    = false
  enable_edlib     = true
  edlib_version    = "65817eae6fdb7e3c7eee62cb84e91b4f89846073"
}
