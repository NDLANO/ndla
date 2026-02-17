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
}

import {
  to = module.kubernetes.module.kong[0].kubernetes_namespace_v1.kong
  id = "kong"
}
