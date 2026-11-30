locals {
  default_tags = {
    Environment = var.env_name
    Terraform   = "true"
  }
}

module "environment" {
  source     = "../../environment"
  env_name   = var.env_name
  aws_region = var.aws_region

  ingress_domain_name        = var.ingress_domain_name
  lookup_ingress_domain_name = var.lookup_ingress_domain_name
  auth0_custom_domain_record = var.auth0_custom_domain_record
  db_components              = var.db_components

  enable_matomo     = var.enable_matomo
  enable_nodebb     = var.enable_nodebb
  enable_bookstack  = var.enable_bookstack
  enable_edlib      = var.enable_edlib
  enable_edlib_urls = var.enable_edlib_urls

  providers = {
    aws.virginia = aws.virginia
  }
}
