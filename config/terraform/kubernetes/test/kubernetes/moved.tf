# Move config maps that were defined in the root of this stack into the shared kubernetes module.
moved {
  from = kubernetes_config_map.article-api-config-map
  to   = module.kubernetes.kubernetes_config_map.article-api-config-map
}

moved {
  from = kubernetes_config_map.audio-api-config-map
  to   = module.kubernetes.kubernetes_config_map.audio-api-config-map
}

moved {
  from = kubernetes_config_map.concept-api-config-map
  to   = module.kubernetes.kubernetes_config_map.concept-api-config-map
}

moved {
  from = kubernetes_config_map.draft-api-config-map
  to   = module.kubernetes.kubernetes_config_map.draft-api-config-map
}

moved {
  from = kubernetes_config_map.editorial-frontend-config-map
  to   = module.kubernetes.kubernetes_config_map.editorial-frontend-config-map
}

moved {
  from = kubernetes_config_map.graphql-api-config-map
  to   = module.kubernetes.kubernetes_config_map.graphql-api-config-map
}

moved {
  from = kubernetes_config_map.ndla-frontend-config-map
  to   = module.kubernetes.kubernetes_config_map.ndla-frontend-config-map
}

moved {
  from = kubernetes_config_map.image-api-config-map
  to   = module.kubernetes.kubernetes_config_map.image-api-config-map
}

moved {
  from = kubernetes_config_map.taxonomy-api-config-map
  to   = module.kubernetes.kubernetes_config_map.taxonomy-api-config-map
}
