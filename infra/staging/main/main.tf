locals {
  account_id = "360689109834"
  env_name   = "staging"
  aws_region = "eu-west-1"

  ingress_domain_name = "a98cc034673c546e1a9796c23e70ca76-fad4093544ed1f51.elb.eu-west-1.amazonaws.com"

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

  ingress_domain_name = local.ingress_domain_name

  enable_matomo     = false
  enable_nodebb     = true
  enable_bookstack  = false
  enable_edlib      = false
  enable_edlib_urls = false

  providers = {
    aws.virginia = aws.virginia
  }
}
