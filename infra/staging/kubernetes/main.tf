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
  edlib_version    = "069412b5dc7dc930dcbe1f2dad671f1760a7a720"
}
