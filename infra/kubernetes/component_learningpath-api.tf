module "learningpath-api-multi-elasticsearch" {
  count  = var.elasticsearch && !local.use_shared_elasticsearch ? 1 : 0
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = local.component_names.learningpath_api
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name

  eck_status = var.crd_applied

  hyph_config_map_name           = kubernetes_config_map_v1.elasticsearch_hyph.metadata[0].name
  compound_words_config_map_name = kubernetes_config_map_v1.elasticsearch_compound_words.metadata[0].name
}
