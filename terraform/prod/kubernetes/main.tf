locals {
  account_id = "950645517739"
  env_name   = "prod"
  default_tags = {
    Environment = "prod"
    Terraform   = "true"
  }
}
module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  max_cluster_nodes = 40

  num_pod_replica_overrides = {
    article-api      = { min = 4 }
    audio-api        = { min = 4 }
    concept-api      = { min = 4 }
    frontpage-api    = { min = 5 }
    graphql-api      = { min = 5 }
    image-api        = { min = 2 }
    image-api-raw    = { min = 6 }
    learningpath-api = { min = 4 }
    myndla-api       = { min = 4 }
    ndla-frontend    = { min = 6, max = 30 }
    oembed-proxy     = { min = 4 }
    search-api       = { min = 6, max = 40 }
    taxonomy-api     = { min = 4, max = 10 }
    nodebb-replicas  = { min = 2, max = 10 }
  }
  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true
}

import {
  to = module.kubernetes.module.kong[0].kubernetes_namespace_v1.kong
  id = "kong"
}
