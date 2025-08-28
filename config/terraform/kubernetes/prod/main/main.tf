locals {
  env_name            = "prod"
  aws_region          = "eu-west-1"
  domain_name         = "api.ndla.no"
  ingress_domain_name = "ab867ae12eedf4635aadedc03a7ed54c-994191622.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "t3a.2xlarge",
    "t3.2xlarge",
    "m5a.2xlarge",
    "m5.2xlarge",
    "r5a.2xlarge",
    "r5.2xlarge"
  ]
  max_worker_instances = 40
  min_worker_instances = 7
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

  instance_type_list   = local.instance_type_list
  spot_price           = local.spot_price
  max_worker_instances = local.max_worker_instances
  min_worker_instances = local.min_worker_instances
}
