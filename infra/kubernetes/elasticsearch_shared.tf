locals {
  use_shared_elasticsearch = var.env_name == "test"
}

module "shared-elasticsearch" {
  count                   = var.elasticsearch && local.use_shared_elasticsearch ? 1 : 0
  source                  = "./elasticsearch-multi"
  env_name                = var.env_name
  component_name          = "shared"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  storage_size            = "20Gi"
  # Scale up to 10 during exam periods
  data_node_count = 5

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

  hyph_config_map_name           = kubernetes_config_map_v1.elasticsearch_hyph.metadata[0].name
  compound_words_config_map_name = kubernetes_config_map_v1.elasticsearch_compound_words.metadata[0].name
}
