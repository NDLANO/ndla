module "concept-api-postgres" {
  source = "./database"

  name     = "concept-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class = lookup(
    var.db_components,
    "concept_api_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "concept-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "concept-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "concept-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "concept-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch
}

module "concept-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "concept-api"
  api_host_variable = "CONCEPT_API_HOST"
  repositories      = local.helm_repositories
}
