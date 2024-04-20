locals {
  env_name = "prod"
}
module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  new_elasticsearch = var.new_elasticsearch

  num_pod_replica_overrides = {
    api-gateway       = { min = 7, max = 15 }
    article-api       = { min = 4 }
    article-converter = { min = 6 }
    audio-api         = { min = 4 }
    concept-api       = { min = 4 }
    frontpage-api     = { min = 5 }
    graphql-api       = { min = 5 }
    image-api         = { min = 6 }
    learningpath-api  = { min = 4 }
    myndla-api        = { min = 4 }
    ndla-frontend     = { min = 6, max = 30 }
    oembed-proxy      = { min = 4 }
    proxy             = { min = 6, max = 30 }
    search-api        = { min = 6, max = 20 }
  }
  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true

  old_ingress_chart  = false
  disable_tf_ingress = false
}
