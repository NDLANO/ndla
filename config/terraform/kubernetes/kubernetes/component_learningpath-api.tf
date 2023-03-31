module "learningpath-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "learningpath-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch

  eck_status = var.crd_applied
}

module "learningpath-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "learningpath-api"
  api_host_variable = "LEARNINGPATH_API_HOST"
  repositories      = local.helm_repositories
}
