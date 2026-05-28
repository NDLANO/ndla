module "learningpath-api-multi-elasticsearch" {
  count  = var.elasticsearch ? 1 : 0
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = local.component_names.learningpath_api
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name

  eck_status = var.crd_applied

  depends_on = [
    kubernetes_config_map_v1.elasticsearch_hyph,
    kubernetes_config_map_v1.elasticsearch_compound_words,
  ]
}
