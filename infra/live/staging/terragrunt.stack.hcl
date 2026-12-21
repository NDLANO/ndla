locals {
  account = {
    account_alias = "ndlastaging"
  }

  auth0 = {
    auth0_domain = "ndla-staging.eu.auth0.com"
  }

  dns = {}

  aws = {
    db_components = {
      article_api_instance_type = "db.t4g.small"
    }

    enable_matomo     = false
    enable_nodebb     = true
    enable_bookstack  = false
    enable_edlib      = true
    enable_edlib_urls = true
  }

  platform = {
    max_cluster_nodes = 20
  }

  kubernetes = {
    enable_bookstack = false
    enable_matomo    = false
    enable_edlib     = true
  }
}

include "common" {
  path = "../common.stack.hcl"
}
