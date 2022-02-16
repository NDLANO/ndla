module "search-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "search-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

