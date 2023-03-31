module "draft-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "draft-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch

  eck_status = var.crd_applied
}

module "draft-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "draft-api"
  api_host_variable = "DRAFT_API_HOST"
  repositories      = local.helm_repositories
}