locals {
  account_id = "360689109834"
  env_name   = "staging"
  aws_region = "eu-west-1"

  // TODO: Remove in cleanup
  kong_ingress_domain_name      = "a63c43ca433684f719883a4d2946b5f1-887919819.eu-west-1.elb.amazonaws.com"
  kgateweay_ingress_domain_name = "a98cc034673c546e1a9796c23e70ca76-fad4093544ed1f51.elb.eu-west-1.amazonaws.com"

  default_tags = {
    Environment = "staging"
    Terraform   = "true"
  }
}

module "staging" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.small"
  }

  ingress_domain_name       = local.kgateweay_ingress_domain_name
  use_network_load_balancer = true

  enable_matomo    = false
  enable_nodebb    = true
  enable_bookstack = false

  providers = {
    aws.virginia = aws.virginia
  }
}
