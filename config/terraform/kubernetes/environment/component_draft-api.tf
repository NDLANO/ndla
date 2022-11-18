module "draft-api-postgres" {
  source = "./database"

  name     = "draft-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class       = lookup(var.db_components, "draft_api_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "draft-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "draft-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "draft-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "draft-api"
  api_host_variable = "DRAFT_API_HOST"
  repositories      = local.helm_repositories
}

module "draft-api-multi-elasticsearch" {
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = "draft-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url

  data_node_count = 3

  resources = {
    requests = {
      cpu    = "2"
      memory = "2.5Gi"
    }
    limits = null
  }

}