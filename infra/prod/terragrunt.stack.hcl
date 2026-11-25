locals {
  auth0 = {
    auth0_domain = "ndla.eu.auth0.com"
  }

  main = {
    ingress_domain_name = "aa523297aeb7d4d85a3806cdb9ec40b7-2cc49bf171efd3de.elb.eu-west-1.amazonaws.com"

    enable_matomo     = true
    enable_nodebb     = true
    enable_bookstack  = true
    enable_edlib      = true
    enable_edlib_urls = true

    db_components = {
      article_api_instance_type      = "db.t4g.small"
      concept_api_instance_type      = "db.t4g.small"
      taxonomy_api_instance_type     = "db.t4g.xlarge"
      matomo_instance_type           = "db.t4g.2xlarge"
      metabase_instance_type         = "db.t4g.small"
      learningpath_api_instance_type = "db.t4g.small"
      myndla_api_instance_type       = "db.t4g.small"
      bookstack_instance_type        = "db.t4g.small"
      nodebb_instance_type           = "db.t4g.small"
      airbyte_instance_type          = "db.t4g.small"
      edlib_hub_instance_type        = "db.m5.large"
    }
  }

  kubernetes = {
    max_cluster_nodes = 40

    num_pod_replica_overrides = {
      article-api      = { min = 4 }
      audio-api        = { min = 4 }
      concept-api      = { min = 4 }
      frontpage-api    = { min = 5 }
      graphql-api      = { min = 5 }
      image-api        = { min = 6 }
      learningpath-api = { min = 4 }
      myndla-api       = { min = 4 }
      ndla-frontend    = { min = 6, max = 30 }
      oembed-proxy     = { min = 4 }
      search-api       = { min = 6, max = 40 }
      taxonomy-api     = { min = 4, max = 10 }
      nodebb-replicas  = { min = 2, max = 10 }
      edlib-hub        = { min = 2, max = 4 }
    }
    enable_matomo    = true
    enable_nodebb    = true
    enable_bookstack = true
    enable_edlib     = true
  }
}

include "units" {
  path = "../units.stack.hcl"
}
