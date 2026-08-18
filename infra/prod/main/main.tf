locals {
  account_id          = "950645517739"
  env_name            = "prod"
  aws_region          = "eu-west-1"
  ingress_domain_name = "aa523297aeb7d4d85a3806cdb9ec40b7-2cc49bf171efd3de.elb.eu-west-1.amazonaws.com"
  default_tags = {
    Environment = "prod"
    Terraform   = "true"
  }
}

module "prod" {
  source     = "../../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  enable_matomo     = true
  enable_nodebb     = true
  enable_bookstack  = true
  enable_edlib      = true
  enable_edlib_urls = false


  db_components = {
    article_api_instance_type      = "db.t3.small"
    taxonomy_api_instance_type     = "db.t4g.xlarge"
    matomo_instance_type           = "***REMOVED***"
    metabase_instance_type         = "db.t3.small"
    learningpath_api_instance_type = "db.t3.small"
    myndla_api_instance_type       = "db.t3.small"
    api_gateway_instance_type      = "db.t3.small"
    bookstack_instance_type        = "db.t3.small"
    nodebb_instance_type           = "db.t3.small"
    airbyte_instance_type          = "db.t4g.small"
    edlib_hub_instance_type        = "db.m5.large"
  }

  ingress_domain_name = local.ingress_domain_name

  providers = {
    aws.virginia = aws.virginia
  }
}
