module "search-api-elasticsearch" {
  source = "./elasticsearch"

  env_name           = var.env_name
  component_name     = "search-api"
  subnet_id          = [module.vpc.private_subnets[0]]
  security_group_ids = [module.eks.worker_security_group_id]
  aws_region         = local.aws_region

  instance_type = "c4.large.elasticsearch"
}

