locals {
  auth0 = {
    auth0_domain = "ndla-test.eu.auth0.com"
  }

  main = {
    ingress_domain_name = "a2050a2b5a0f948a39d90ba8f19d294c-03c2efc6ec23aaa9.elb.eu-west-1.amazonaws.com"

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
