module "search-api-multi-elasticsearch" {
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = "search-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url

  data_node_count = 3

  eck_status = var.crd_applied
  resources = {
    requests = {
      cpu    = "2"
      memory = "2.5Gi"
    }
    limits = null
  }
  point_to_new = var.new_elasticsearch

}
