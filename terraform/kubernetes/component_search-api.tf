module "search-api-multi-elasticsearch" {
  count                   = var.elasticsearch ? 1 : 0
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = local.component_names.search_api
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  storage_size            = "8Gi"
  # Scale up to 10 during exam periods
  data_node_count = 10

  eck_status = var.crd_applied

  es-java-opts = "-Xmx4g -Xms4g"
  resources = {
    requests = {
      memory = "6Gi"
    }
    limits = {
      memory = "6Gi"
    }
  }

  depends_on = [
    kubernetes_config_map_v1.elasticsearch_hyph,
    kubernetes_config_map_v1.elasticsearch_compound_words,
  ]
}
