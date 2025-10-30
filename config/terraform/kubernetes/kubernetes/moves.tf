moved {
  from = module.search-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.search-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.search-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.search-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.search-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.search-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.learningpath-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.learningpath-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.learningpath-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.learningpath-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.learningpath-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.learningpath-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.article-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.article-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.article-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.article-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.article-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.article-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.draft-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.draft-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.draft-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.draft-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.draft-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.draft-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.concept-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.concept-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.concept-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.concept-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.concept-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.concept-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.image-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.image-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.image-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.image-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.image-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.image-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.audio-api-multi-elasticsearch.kubernetes_service_v1.client_node_service
  to   = module.audio-api-multi-elasticsearch[0].kubernetes_service_v1.client_node_service
}

moved {
  from = module.audio-api-multi-elasticsearch.kubernetes_config_map.search-config-map
  to   = module.audio-api-multi-elasticsearch[0].kubernetes_config_map.search-config-map
}

moved {
  from = module.audio-api-multi-elasticsearch.kubectl_manifest.elasticsearch-cluster-resource[0]
  to   = module.audio-api-multi-elasticsearch[0].kubectl_manifest.elasticsearch-cluster-resource[0]
}

moved {
  from = module.learningpath-api-index-cronjob.helm_release.index-cron-job
  to   = module.learningpath-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.article-api-index-cronjob.helm_release.index-cron-job
  to   = module.article-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.image-api-index-cronjob.helm_release.index-cron-job
  to   = module.image-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.draft-api-index-cronjob.helm_release.index-cron-job
  to   = module.draft-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.article-api-index-cronjob.helm_release.index-cron-job
  to   = module.article-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.concept-api-index-cronjob.helm_release.index-cron-job
  to   = module.concept-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.learningpath-api-index-cronjob.helm_release.index-cron-job
  to   = module.learningpath-api-index-cronjob[0].helm_release.index-cron-job
}

moved {
  from = module.audio-api-index-cronjob.helm_release.index-cron-job
  to   = module.audio-api-index-cronjob[0].helm_release.index-cron-job
}
