resource "kubernetes_config_map" "common" {
  metadata {
    name      = "common"
    namespace = "default"
  }
  data = {
    API_GATEWAY_HOST : "api-gateway"
    ARTICLE_API_HOST : "article-api"
    ARTICLE_ATTACHMENT_S3_BUCKET : data.terraform_remote_state.environment.outputs.article-api-attachments-s3-bucket-name
    AUDIO_API_HOST : "audio-api"
    AUDIO_FILE_S3_BUCKET : data.terraform_remote_state.environment.outputs.audio-api-s3-bucket-name
    TRANSCRIBE_FILE_S3_BUCKET : data.terraform_remote_state.environment.outputs.transcriptions-s3-bucket-name
    CONCEPT_API_HOST : "concept-api"
    DRAFT_API_HOST : "draft-api"
    FRONTPAGE_API_HOST : "frontpage-api"
    IMAGE_API_HOST : "image-api"
    IMAGE_FILE_S3_BUCKET : data.terraform_remote_state.environment.outputs.image-api-s3-bucket-name
    LEARNINGPATH_API_HOST : "learningpath-api"
    MYNDLA_API_HOST : "myndla-api"
    NDLA_ENVIRONMENT : var.env_name
    NDLA_IS_KUBERNETES : "obviously"
    SEARCH_API_HOST : "search-api"
    TAXONOMY_API_HOST : "taxonomy-api"
  }
}
