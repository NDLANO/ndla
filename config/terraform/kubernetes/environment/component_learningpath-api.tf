module "learningpath-api-postgres" {
  source = "./database"

  name     = "learningpath-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class = lookup(
    var.db_components,
    "learningpath_api_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "learningpath-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "learningpath-api"
  subnet_id               = [module.vpc.private_subnets[0]]
  security_group_ids      = [module.eks.worker_security_group_id]
  aws_region              = local.aws_region
  instance_type           = lookup(var.elasticsearch_instance_types, "learningpath-api", "t2.small.elasticsearch")
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "learningpath-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "learningpath-api"
  api_host_variable = "LEARNINGPATH_API_HOST"
  repositories      = local.helm_repositories
}