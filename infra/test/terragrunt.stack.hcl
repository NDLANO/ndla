locals {
  auth0 = {
    auth0_domain = "ndla-test.eu.auth0.com"
  }

  main = {
    enable_matomo     = true
    enable_nodebb     = true
    enable_bookstack  = true
    enable_edlib      = true
    enable_edlib_urls = true
  }

  kubernetes = {
    max_cluster_nodes = 20

    enable_bookstack = true
    enable_matomo    = true
    enable_edlib     = true
    edlib_version    = "65817eae6fdb7e3c7eee62cb84e91b4f89846073"
  }
}

include "units" {
  path = "../units.stack.hcl"
}
