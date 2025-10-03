locals {
  account_id          = "950645517739"
  env_name            = "prod"
  aws_region          = "eu-west-1"
  domain_name         = "api.ndla.no"
  ingress_domain_name = "a2365b117254c46eca056de03f26f3ba-1064696310.eu-west-1.elb.amazonaws.com"
  default_tags = {
    Environment = "prod"
    Terraform   = "true"
  }
}

module "prod" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true

  db_components = {
    article_api_instance_type      = "db.t3.small"
    taxonomy_api_instance_type     = "db.t4g.xlarge"
    matomo_instance_type           = "***REMOVED***"
    metabase_instance_type         = "db.t3.small"
    learningpath_api_instance_type = "db.t3.small"
    myndla_api_instance_type       = "db.t3.small"
    api_gateway_instance_type      = "db.t3.small"
    bookstack_instance_type        = "db.t3.small"
  }

  env-zone-id-override = aws_route53_zone.ndla-no.zone_id

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  providers = {
    aws.virginia = aws.virginia
  }
}
