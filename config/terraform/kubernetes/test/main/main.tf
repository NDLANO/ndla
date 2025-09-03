locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "aab7858b7c7184c549e4df8b2bdd9f5e-2004935477.eu-west-1.elb.amazonaws.com"

  min_worker_instances = 6
}

module "test" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  min_worker_instances = local.min_worker_instances

  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true
}
