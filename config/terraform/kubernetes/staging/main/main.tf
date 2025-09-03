locals {
  env_name            = "staging"
  aws_region          = "eu-west-1"
  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "a56c73c93da5744678bab9c21ebba32f-16225947.eu-west-1.elb.amazonaws.com"

  min_worker_instances = 7
}

module "staging" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.small"
  }

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  min_worker_instances = local.min_worker_instances

  enable_matomo    = false
  enable_nodebb    = true
  enable_bookstack = false
}
