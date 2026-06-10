locals {
  feide_env = contains(["test", "staging"], local.lookup_env) ? "test" : "prod"

  local_common_config_map_extras = var.env_name == "local" ? {
    NODE_TLS_REJECT_UNAUTHORIZED = "0"
    BACKEND_API_DOMAIN           = "https://api.local.ndla.no"
  } : {}
}

data "onepassword_item" "feide_client" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "feide-client-${local.feide_env}"
}

resource "kubernetes_config_map" "common" {
  metadata {
    name      = "common"
    namespace = "default"
  }
  data = merge({
    API_GATEWAY_HOST : var.enable_kgateway ? "kgateway-internal.kgateway-system.svc.cluster.local" : "internal-kong-proxy.kong.svc.cluster.local"
    ARTICLE_API_HOST : "article-api.default.svc.cluster.local"
    ARTICLE_ATTACHMENT_S3_BUCKET : local.environment.article-api-attachments-s3-bucket-name
    AUDIO_API_HOST : "audio-api.default.svc.cluster.local"
    AUDIO_FILE_S3_BUCKET : local.environment.audio-api-s3-bucket-name
    TRANSCRIBE_FILE_S3_BUCKET : local.environment.transcription-s3-bucket-name
    CONCEPT_API_HOST : "concept-api.default.svc.cluster.local"
    DRAFT_API_HOST : "draft-api.default.svc.cluster.local"
    FRONTPAGE_API_HOST : "frontpage-api.default.svc.cluster.local"
    NDLA_FRONTEND_HOST : "ndla-frontend.default.svc.cluster.local"
    IMAGE_API_HOST : "image-api.default.svc.cluster.local"
    IMAGE_FILE_S3_BUCKET : local.environment.image-api-s3-bucket-name
    LEARNINGPATH_API_HOST : "learningpath-api.default.svc.cluster.local"
    MYNDLA_API_HOST : "myndla-api.default.svc.cluster.local"
    GRAPHQL_API_HOST : "graphql-api.default.svc.cluster.local"
    NDLA_ENVIRONMENT : var.env_name
    NDLA_IS_KUBERNETES : "obviously"
    OTEL_EXPORTER_OTLP_ENDPOINT : "http://opentelemetry-collector.monitoring.svc.cluster.local:4318"
    OTEL_EXPORTER_OTLP_PROTOCOL : "http/protobuf"
    OTEL_RESOURCE_ATTRIBUTES : "deployment.environment=${var.env_name}"
    SEARCH_API_HOST : "search-api.default.svc.cluster.local"
    TAXONOMY_API_HOST : "taxonomy-api.default.svc.cluster.local"
    IMAGE_API_CLOUDFRONT_DOMAIN = "https://${local.environment.image_api_cloudfront_domain}"
    FEIDE_CLIENT_ID             = data.onepassword_item.feide_client.username
  }, local.local_common_config_map_extras)
}
