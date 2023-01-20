module "concept-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "concept-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch

  eck_status = var.crd_applied
}

module "concept-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "concept-api"
  api_host_variable = "CONCEPT_API_HOST"
  repositories      = local.helm_repositories
}