locals {
  account_id = "784120951859"
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name = "${local.env_name}.api.ndla.no"
  # ingress_domain_name = "aab7858b7c7184c549e4df8b2bdd9f5e-2004935477.eu-west-1.elb.amazonaws.com"
  ingress_domain_name = "a601131914df24b129dc8756f0ac9c79-1823379477.eu-west-1.elb.amazonaws.com"
  default_tags = {
    Environment = "test"
    Terraform   = "true"
  }
}

module "test" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true

  providers = {
    aws.virginia = aws.virginia
  }
}
