# State moves from when infra/roots/kubernetes wrapped this module. Remove once applied in every environment.

moved {
  from = module.kubernetes.kubernetes_config_map.auth_aws
  to   = kubernetes_config_map.auth_aws
}

moved {
  from = module.kubernetes.helm_release.aws_load_balancer_controller
  to   = helm_release.aws_load_balancer_controller
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.bookstack_theme_misc_config
  to   = kubernetes_config_map_v1.bookstack_theme_misc_config
}

moved {
  from = module.kubernetes.kubernetes_deployment.bookstack-deployment
  to   = kubernetes_deployment.bookstack-deployment
}

moved {
  from = module.kubernetes.kubernetes_service.bookstack-service
  to   = kubernetes_service.bookstack-service
}

moved {
  from = module.kubernetes.kubernetes_secret.bookstack-secret
  to   = kubernetes_secret.bookstack-secret
}

moved {
  from = module.kubernetes.kubernetes_namespace.cert-manager-ns
  to   = kubernetes_namespace.cert-manager-ns
}

moved {
  from = module.kubernetes.helm_release.cert-manager
  to   = helm_release.cert-manager
}

moved {
  from = module.kubernetes.kubectl_manifest.cluster-issuer
  to   = kubectl_manifest.cluster-issuer
}

moved {
  from = module.kubernetes.kubectl_manifest.self-signed-issuer
  to   = kubectl_manifest.self-signed-issuer
}

moved {
  from = module.kubernetes.kubectl_manifest.root-ca-certificate
  to   = kubectl_manifest.root-ca-certificate
}

moved {
  from = module.kubernetes.kubectl_manifest.ca-issuer
  to   = kubectl_manifest.ca-issuer
}

moved {
  from = module.kubernetes.kubernetes_config_map.common
  to   = kubernetes_config_map.common
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.common_java_opts
  to   = kubernetes_config_map_v1.common_java_opts
}

moved {
  from = module.kubernetes.kubernetes_config_map.article-api-config-map
  to   = kubernetes_config_map.article-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.audio-api-config-map
  to   = kubernetes_config_map.audio-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.concept-api-config-map
  to   = kubernetes_config_map.concept-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.draft-api-config-map
  to   = kubernetes_config_map.draft-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.oembed-proxy-config-map
  to   = kubernetes_config_map.oembed-proxy-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.editorial-frontend-config-map
  to   = kubernetes_config_map.editorial-frontend-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.graphql-api-config-map
  to   = kubernetes_config_map.graphql-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.ndla-frontend-config-map
  to   = kubernetes_config_map.ndla-frontend-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.image-api-config-map
  to   = kubernetes_config_map.image-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.taxonomy-api-config-map
  to   = kubernetes_config_map.taxonomy-api-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.edlib-hub-config-map
  to   = kubernetes_config_map.edlib-hub-config-map
}

moved {
  from = module.kubernetes.kubernetes_config_map.edlib-contentauthor-config-map
  to   = kubernetes_config_map.edlib-contentauthor-config-map
}

moved {
  from = module.kubernetes.kubernetes_secret.database-secrets
  to   = kubernetes_secret.database-secrets
}

moved {
  from = module.kubernetes.kubernetes_config_map.api_documentation_config
  to   = kubernetes_config_map.api_documentation_config
}

moved {
  from = module.kubernetes.module.deployment_api_documentation
  to   = module.deployment_api_documentation
}

moved {
  from = module.kubernetes.kubernetes_service_v1.api_documentation
  to   = kubernetes_service_v1.api_documentation
}

moved {
  from = module.kubernetes.module.deployment_article_api
  to   = module.deployment_article_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.article_api
  to   = kubernetes_service_v1.article_api
}

moved {
  from = module.kubernetes.module.deployment_audio_api
  to   = module.deployment_audio_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.audio_api
  to   = kubernetes_service_v1.audio_api
}

moved {
  from = module.kubernetes.module.deployment_concept_api
  to   = module.deployment_concept_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.concept_api
  to   = kubernetes_service_v1.concept_api
}

moved {
  from = module.kubernetes.kubernetes_cron_job_v1.cronjob_index_api
  to   = kubernetes_cron_job_v1.cronjob_index_api
}

moved {
  from = module.kubernetes.kubernetes_service_account_v1.cronjob_sitemap
  to   = kubernetes_service_account_v1.cronjob_sitemap
}

moved {
  from = module.kubernetes.kubernetes_cron_job_v1.cronjob_sitemap
  to   = kubernetes_cron_job_v1.cronjob_sitemap
}

moved {
  from = module.kubernetes.module.deployment_draft_api
  to   = module.deployment_draft_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.draft_api
  to   = kubernetes_service_v1.draft_api
}

moved {
  from = module.kubernetes.kubernetes_config_map.editorial_frontend_runtime
  to   = kubernetes_config_map.editorial_frontend_runtime
}

moved {
  from = module.kubernetes.module.deployment_editorial_frontend
  to   = module.deployment_editorial_frontend
}

moved {
  from = module.kubernetes.kubernetes_service_v1.editorial_frontend
  to   = kubernetes_service_v1.editorial_frontend
}

moved {
  from = module.kubernetes.kubernetes_service_account_v1.edlib_contentauthor
  to   = kubernetes_service_account_v1.edlib_contentauthor
}

moved {
  from = module.kubernetes.kubernetes_job_v1.edlib_contentauthor_migrate
  to   = kubernetes_job_v1.edlib_contentauthor_migrate
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_contentauthor
  to   = kubernetes_deployment_v1.edlib_contentauthor
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_contentauthor_worker
  to   = kubernetes_deployment_v1.edlib_contentauthor_worker
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_contentauthor_scheduler
  to   = kubernetes_deployment_v1.edlib_contentauthor_scheduler
}

moved {
  from = module.kubernetes.kubernetes_service_v1.edlib_contentauthor
  to   = kubernetes_service_v1.edlib_contentauthor
}

moved {
  from = module.kubernetes.kubernetes_pod_disruption_budget_v1.edlib_contentauthor
  to   = kubernetes_pod_disruption_budget_v1.edlib_contentauthor
}

moved {
  from = module.kubernetes.kubernetes_pod_disruption_budget_v1.edlib_contentauthor_worker
  to   = kubernetes_pod_disruption_budget_v1.edlib_contentauthor_worker
}

moved {
  from = module.kubernetes.kubernetes_service_account_v1.edlib_hub
  to   = kubernetes_service_account_v1.edlib_hub
}

moved {
  from = module.kubernetes.kubernetes_job_v1.edlib_hub_migrate
  to   = kubernetes_job_v1.edlib_hub_migrate
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_hub
  to   = kubernetes_deployment_v1.edlib_hub
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_hub_worker
  to   = kubernetes_deployment_v1.edlib_hub_worker
}

moved {
  from = module.kubernetes.kubernetes_deployment_v1.edlib_hub_scheduler
  to   = kubernetes_deployment_v1.edlib_hub_scheduler
}

moved {
  from = module.kubernetes.kubernetes_service_v1.edlib_hub
  to   = kubernetes_service_v1.edlib_hub
}

moved {
  from = module.kubernetes.kubernetes_service_v1.edlib
  to   = kubernetes_service_v1.edlib
}

moved {
  from = module.kubernetes.kubernetes_pod_disruption_budget_v1.edlib_hub
  to   = kubernetes_pod_disruption_budget_v1.edlib_hub
}

moved {
  from = module.kubernetes.kubernetes_pod_disruption_budget_v1.edlib_hub_worker
  to   = kubernetes_pod_disruption_budget_v1.edlib_hub_worker
}

moved {
  from = module.kubernetes.module.deployment_frontpage_api
  to   = module.deployment_frontpage_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.frontpage_api
  to   = kubernetes_service_v1.frontpage_api
}

moved {
  from = module.kubernetes.kubernetes_cron_job_v1.cronjob_frontpage_top_pages
  to   = kubernetes_cron_job_v1.cronjob_frontpage_top_pages
}

moved {
  from = module.kubernetes.module.deployment_graphql_api
  to   = module.deployment_graphql_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.graphql_api
  to   = kubernetes_service_v1.graphql_api
}

moved {
  from = module.kubernetes.module.deployment_image_api
  to   = module.deployment_image_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.image_api
  to   = kubernetes_service_v1.image_api
}

moved {
  from = module.kubernetes.module.deployment_learningpath_api
  to   = module.deployment_learningpath_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.learningpath_api
  to   = kubernetes_service_v1.learningpath_api
}

moved {
  from = module.kubernetes.module.deployment_myndla_api
  to   = module.deployment_myndla_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.myndla_api
  to   = kubernetes_service_v1.myndla_api
}

moved {
  from = module.kubernetes.kubernetes_cron_job_v1.inactive_users_cronjob
  to   = kubernetes_cron_job_v1.inactive_users_cronjob
}

moved {
  from = module.kubernetes.kubernetes_config_map.ndla_frontend_runtime
  to   = kubernetes_config_map.ndla_frontend_runtime
}

moved {
  from = module.kubernetes.module.deployment_ndla_frontend
  to   = module.deployment_ndla_frontend
}

moved {
  from = module.kubernetes.kubernetes_service_v1.ndla_frontend
  to   = kubernetes_service_v1.ndla_frontend
}

moved {
  from = module.kubernetes.module.deployment_oembed_proxy
  to   = module.deployment_oembed_proxy
}

moved {
  from = module.kubernetes.kubernetes_service_v1.oembed_proxy
  to   = kubernetes_service_v1.oembed_proxy
}

moved {
  from = module.kubernetes.kubernetes_config_map.search_api_config
  to   = kubernetes_config_map.search_api_config
}

moved {
  from = module.kubernetes.module.deployment_search_api
  to   = module.deployment_search_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.search_api
  to   = kubernetes_service_v1.search_api
}

moved {
  from = module.kubernetes.kubernetes_cron_job_v1.search_api_index
  to   = kubernetes_cron_job_v1.search_api_index
}

moved {
  from = module.kubernetes.kubernetes_config_map.taxonomy_api_runtime
  to   = kubernetes_config_map.taxonomy_api_runtime
}

moved {
  from = module.kubernetes.module.deployment_taxonomy_api
  to   = module.deployment_taxonomy_api
}

moved {
  from = module.kubernetes.kubernetes_service_v1.taxonomy_api
  to   = kubernetes_service_v1.taxonomy_api
}

moved {
  from = module.kubernetes.kubernetes_manifest.efs_storage_class
  to   = kubernetes_manifest.efs_storage_class
}

moved {
  from = module.kubernetes.kubernetes_namespace.elasticsearch-ns
  to   = kubernetes_namespace.elasticsearch-ns
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.elasticsearch_hyph
  to   = kubernetes_config_map_v1.elasticsearch_hyph
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.elasticsearch_compound_words
  to   = kubernetes_config_map_v1.elasticsearch_compound_words
}

moved {
  from = module.kubernetes.helm_release.elastic-eck
  to   = helm_release.elastic-eck
}

moved {
  from = module.kubernetes.kubernetes_storage_class.gp3-storage-class
  to   = kubernetes_storage_class.gp3-storage-class
}

moved {
  from = module.kubernetes.module.shared-elasticsearch
  to   = module.shared-elasticsearch
}

moved {
  from = module.kubernetes.helm_release.fluentbit-cloudwatch
  to   = helm_release.fluentbit-cloudwatch
}

moved {
  from = module.kubernetes.kubectl_manifest.gateway_api
  to   = kubectl_manifest.gateway_api
}

moved {
  from = module.kubernetes.kubernetes_namespace_v1.goldilocks-namespace
  to   = kubernetes_namespace_v1.goldilocks-namespace
}

moved {
  from = module.kubernetes.helm_release.goldilocks
  to   = helm_release.goldilocks
}

moved {
  from = module.kubernetes.kubernetes_namespace_v1.aws_observability
  to   = kubernetes_namespace_v1.aws_observability
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.aws_logging
  to   = kubernetes_config_map_v1.aws_logging
}

moved {
  from = module.kubernetes.helm_release.karpenter_crd
  to   = helm_release.karpenter_crd
}

moved {
  from = module.kubernetes.helm_release.karpenter
  to   = helm_release.karpenter
}

moved {
  from = module.kubernetes.kubectl_manifest.karpenter-node-class-v1
  to   = kubectl_manifest.karpenter-node-class-v1
}

moved {
  from = module.kubernetes.kubectl_manifest.karpenter-node-pool
  to   = kubectl_manifest.karpenter-node-pool
}

moved {
  from = module.kubernetes.module.kgateway
  to   = module.kgateway
}

moved {
  from = module.kubernetes.module.matomo
  to   = module.matomo
}

moved {
  from = module.kubernetes.kubernetes_secret.edlib_meilisearch
  to   = kubernetes_secret.edlib_meilisearch
}

moved {
  from = module.kubernetes.kubernetes_deployment.edlib_meilisearch
  to   = kubernetes_deployment.edlib_meilisearch
}

moved {
  from = module.kubernetes.kubernetes_service.edlib_meilisearch
  to   = kubernetes_service.edlib_meilisearch
}

moved {
  from = module.kubernetes.helm_release.metrics-server
  to   = helm_release.metrics-server
}

moved {
  from = module.kubernetes.kubernetes_namespace.monitoring-namespace
  to   = kubernetes_namespace.monitoring-namespace
}

moved {
  from = module.kubernetes.helm_release.kube-prometheus-stack
  to   = helm_release.kube-prometheus-stack
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-database
  to   = kubernetes_secret.grafana-database
}

moved {
  from = module.kubernetes.kubernetes_persistent_volume_v1.prometheus_pv
  to   = kubernetes_persistent_volume_v1.prometheus_pv
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-datasources
  to   = kubernetes_secret.grafana-datasources
}

moved {
  from = module.kubernetes.kubernetes_config_map.grafana-dashboards
  to   = kubernetes_config_map.grafana-dashboards
}

moved {
  from = module.kubernetes.kubernetes_config_map.grafana-dashboard-api-consumers
  to   = kubernetes_config_map.grafana-dashboard-api-consumers
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-contact-point
  to   = kubernetes_secret.grafana-contact-point
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-alerts
  to   = kubernetes_secret.grafana-alerts
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-noticiation-policy
  to   = kubernetes_secret.grafana-noticiation-policy
}

moved {
  from = module.kubernetes.module.nodebb
  to   = module.nodebb
}

moved {
  from = module.kubernetes.kubernetes_namespace.opentelemetry-operator-namespace
  to   = kubernetes_namespace.opentelemetry-operator-namespace
}

moved {
  from = module.kubernetes.helm_release.opentelemetry-operator
  to   = helm_release.opentelemetry-operator
}

moved {
  from = module.kubernetes.kubectl_manifest.ndla-instrumentation
  to   = kubectl_manifest.ndla-instrumentation
}

moved {
  from = module.kubernetes.helm_release.opentelemetry-collector
  to   = helm_release.opentelemetry-collector
}

moved {
  from = module.kubernetes.module.article-api-autoscaler
  to   = module.article-api-autoscaler
}

moved {
  from = module.kubernetes.module.audio-api-autoscaler
  to   = module.audio-api-autoscaler
}

moved {
  from = module.kubernetes.module.concept-api-autoscaler
  to   = module.concept-api-autoscaler
}

moved {
  from = module.kubernetes.module.draft-api-autoscaler
  to   = module.draft-api-autoscaler
}

moved {
  from = module.kubernetes.module.editorial-frontend-autoscaler
  to   = module.editorial-frontend-autoscaler
}

moved {
  from = module.kubernetes.module.frontpage-api-autoscaler
  to   = module.frontpage-api-autoscaler
}

moved {
  from = module.kubernetes.module.graphql-api-autoscaler
  to   = module.graphql-api-autoscaler
}

moved {
  from = module.kubernetes.module.image-api-autoscaler
  to   = module.image-api-autoscaler
}

moved {
  from = module.kubernetes.module.learningpath-api-autoscaler
  to   = module.learningpath-api-autoscaler
}

moved {
  from = module.kubernetes.module.myndla-api-autoscaler
  to   = module.myndla-api-autoscaler
}

moved {
  from = module.kubernetes.module.ndla-frontend-autoscaler
  to   = module.ndla-frontend-autoscaler
}

moved {
  from = module.kubernetes.module.oembed-proxy-autoscaler
  to   = module.oembed-proxy-autoscaler
}

moved {
  from = module.kubernetes.module.search-api-autoscaler
  to   = module.search-api-autoscaler
}

moved {
  from = module.kubernetes.module.taxonomy-api-autoscaler
  to   = module.taxonomy-api-autoscaler
}

moved {
  from = module.kubernetes.module.nodebb-replica-autoscaler
  to   = module.nodebb-replica-autoscaler
}

moved {
  from = module.kubernetes.module.edlib-hub-autoscaler
  to   = module.edlib-hub-autoscaler
}

moved {
  from = module.kubernetes.module.edlib-contentauthor-autoscaler
  to   = module.edlib-contentauthor-autoscaler
}

moved {
  from = module.kubernetes.module.edlib-hub-worker-autoscaler
  to   = module.edlib-hub-worker-autoscaler
}

moved {
  from = module.kubernetes.module.edlib-contentauthor-worker-autoscaler
  to   = module.edlib-contentauthor-worker-autoscaler
}

moved {
  from = module.kubernetes.module.secrets
  to   = module.secrets
}

moved {
  from = module.kubernetes.kubernetes_storage_class.gp3-base-storage-class
  to   = kubernetes_storage_class.gp3-base-storage-class
}

moved {
  from = module.kubernetes.kubernetes_storage_class.gp3-default-storage-class
  to   = kubernetes_storage_class.gp3-default-storage-class
}

moved {
  from = module.kubernetes.kubernetes_storage_class.gp2
  to   = kubernetes_storage_class.gp2
}

moved {
  from = module.kubernetes.kubernetes_annotations.default-storageclass
  to   = kubernetes_annotations.default-storageclass
}

moved {
  from = module.kubernetes.helm_release.tempo
  to   = helm_release.tempo
}

moved {
  from = module.kubernetes.kubernetes_secret.grafana-tempo-datasource
  to   = kubernetes_secret.grafana-tempo-datasource
}

moved {
  from = module.kubernetes.kubernetes_config_map.backend_valkey
  to   = kubernetes_config_map.backend_valkey
}

moved {
  from = module.kubernetes.kubernetes_config_map.edlib_valkey
  to   = kubernetes_config_map.edlib_valkey
}

moved {
  from = module.kubernetes.kubernetes_config_map.nodebb_valkey
  to   = kubernetes_config_map.nodebb_valkey
}
