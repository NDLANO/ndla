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
}

import {
  to = module.kubernetes.module.kong[0].kubernetes_namespace_v1.kong
  id = "kong"
}
