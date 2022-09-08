module "search-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "search-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url

  num-cluster-pods = 5

  resources = {
    requests = {
      cpu    = "2"
      memory = "2.5Gi"
    }
    limits = null
  }

}

module "search-api-multi-elasticsearch" {
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = "search-api"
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

