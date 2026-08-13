locals {
  account_id = "784120951859"
  env_name   = "test"
  aws_region = "eu-west-1"

  ingress_domain_name = "a2050a2b5a0f948a39d90ba8f19d294c-03c2efc6ec23aaa9.elb.eu-west-1.amazonaws.com"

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

  enable_matomo     = true
  enable_nodebb     = true
  enable_bookstack  = true
  enable_edlib      = true
  enable_edlib_urls = true

  providers = {
    aws.virginia = aws.virginia
  }
}
