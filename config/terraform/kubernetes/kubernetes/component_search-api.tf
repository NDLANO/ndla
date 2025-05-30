module "search-api-multi-elasticsearch" {
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = "search-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  storage_size            = "8Gi"
  # Scale up to 10 during exam periods
  data_node_count = 5

  eck_status   = var.crd_applied
  point_to_new = var.new_elasticsearch

  es-java-opts = "-Xmx4g -Xms4g"
  resources = {
    requests = {
      memory = "6Gi"
    }
    limits = {
      memory = "6Gi"
    }
  }

}
