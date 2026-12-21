locals {
  account = {
    account_alias = "ndlano"
  }

  auth0 = {
    auth0_domain = "ndla-test.eu.auth0.com"
  }

  dns = {}

  aws = {
    enable_matomo     = true
    enable_nodebb     = true
    enable_bookstack  = true
    enable_edlib      = true
    enable_edlib_urls = true
  }

  platform = {
    max_cluster_nodes = 20
  }

  kubernetes = {
    enable_bookstack  = true
    enable_matomo     = true
    enable_edlib      = true
    enable_mcp_server = true
    edlib_version     = "4cb9127b7b2886e05471b8136f2dd2ef70ac8681"
  }
}

include "common" {
  path = "../common.stack.hcl"
}

unit "github-org-secrets" {
  source = "../../catalog/units/github-org-secrets"
  path   = "github-org-secrets"
}

unit "local-s3-buckets" {
  source = "../../catalog/units/local-s3-buckets"
  path   = "local-s3-buckets"
}

unit "vercel" {
  source = "../../catalog/units/vercel"
  path   = "vercel"
}
