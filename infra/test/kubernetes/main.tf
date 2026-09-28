locals {
  account_id = "784120951859"
  env_name   = "test"
  default_tags = {
    Environment = "test"
    Terraform   = "true"
  }
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  max_cluster_nodes = 20

  enable_bookstack = true
  enable_matomo    = true
  enable_edlib     = true
  edlib_version    = "e240bf0eac0d39cb613cd5b132686c855e2d90b1"
}
