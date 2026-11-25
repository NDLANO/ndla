locals {
  auth0 = {
    auth0_domain = "ndla-staging.eu.auth0.com"
  }

  main = {
    ingress_domain_name = "a98cc034673c546e1a9796c23e70ca76-fad4093544ed1f51.elb.eu-west-1.amazonaws.com"

    db_components = {
      article_api_instance_type = "db.t4g.small"
    }

    enable_matomo     = false
    enable_nodebb     = true
    enable_bookstack  = false
    enable_edlib      = true
    enable_edlib_urls = true
  }

  kubernetes = {
    max_cluster_nodes = 20

    enable_bookstack = false
    enable_matomo    = false
    enable_edlib     = true
    edlib_version    = "65817eae6fdb7e3c7eee62cb84e91b4f89846073"
  }
}

include "units" {
  path = "../units.stack.hcl"
}
