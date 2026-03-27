locals {
  account_id = "784120951859"
  env_name   = "test"
  aws_region = "eu-west-1"

  ingress_domain_name = "a55ab73b8a8dd4fa490e2d33d8909ec7-1992831660.eu-west-1.elb.amazonaws.com"
  default_tags = {
    Environment = "test"
    Terraform   = "true"
  }
}

module "test" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  ingress_domain_name = local.ingress_domain_name

  enable_matomo    = true
  enable_nodebb    = true
  enable_bookstack = true

  providers = {
    aws.virginia = aws.virginia
  }
}
