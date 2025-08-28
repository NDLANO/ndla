locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "aab7858b7c7184c549e4df8b2bdd9f5e-2004935477.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "t3a.2xlarge",
    "t3.2xlarge",
    "m5a.2xlarge",
    "m5.2xlarge",
    "r5a.2xlarge",
    "r5.2xlarge"
  ]
  max_worker_instances = 20
  min_worker_instances = 6
}

module "test" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  instance_type_list   = local.instance_type_list
  spot_price           = local.spot_price
  max_worker_instances = local.max_worker_instances
  min_worker_instances = local.min_worker_instances

  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true
}
