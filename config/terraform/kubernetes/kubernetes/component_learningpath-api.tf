module "learningpath-api-multi-elasticsearch" {
  count  = var.elasticsearch ? 1 : 0
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "learningpath-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name

  eck_status = var.crd_applied
}

module "learningpath-api-index-cronjob" {
  count             = local.aws_count
  source            = "./index_api"
  component_name    = "learningpath-api"
  api_host_variable = "LEARNINGPATH_API_HOST"
  repositories      = local.helm_repositories
}
