locals {
  directory_config = "${path.cwd}/Kong" #TODO: set correct path
  files_in_order = [
    "globals.yml",
    "services.yml",
    "consumers.yml",
    "plugins.yml",
  ]
}

resource "kubernetes_config_map" "article-api-config-map" {
  metadata {
    name = "article-api-config"
  }

  data = {
  }
}

resource "kubernetes_config_map" "audio-api-config-map" {
  metadata {
    name = "audio-api-config"
  }

  data = {
    TRANSCRIBE_FILE_S3_BUCKET        = data.terraform_remote_state.kubernetes.outputs.transcription-s3-bucket-name
    TRANSCRIBE_FILE_S3_BUCKET_REGION = data.terraform_remote_state.kubernetes.outputs.transcription-s3-bucket-region
  }
}

resource "kubernetes_config_map" "concept-api-config-map" {
  metadata {
    name = "concept-api-config"
  }

  data = {
  }
}

resource "kubernetes_config_map" "draft-api-config-map" {
  metadata {
    name = "draft-api-config"
  }

  data = {
  }
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = {
    H5PMETA_ENABLED            = "true"
    QUALITY_EVALUATION_ENABLED = "true"
    ENABLE_H5P_COPY            = "true"
    ENABLE_MATOMO_DATA         = "true"
    ENABLE_UPDATE_GREP_CODES   = "true"
    NDLA_AI_MODEL_REGION       = data.terraform_remote_state.kubernetes.outputs.aws_region
    NDLA_AI_MODEL_ID           = data.terraform_remote_state.kubernetes.outputs.bedrock-model.model_id
    NDLA_AI_SECRET_ID          = data.terraform_remote_state.kubernetes.outputs.bedrock-user.access_key_id
    NDLA_AI_SECRET_KEY         = data.terraform_remote_state.kubernetes.outputs.bedrock-user.access_key_secret
    TRANSCRIBE_FILE_S3_BUCKET  = data.terraform_remote_state.kubernetes.outputs.transcription-s3-bucket-name

  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = {
    ENABLE_NODEBB               = "true"
    MYNDLA_LEARNINGPATH_ENABLED = "true"
    EXTERNAL_ARENA              = "true"
    ARENA_DOMAIN                = data.terraform_remote_state.kubernetes.outputs.nodebb-url
  }
}

resource "kubernetes_config_map" "api-gatway-config" {
  metadata {
    name = "api-gateway-config"
  }

  data = {
    "kong.yml" = join("\n", [for f in local.files_in_order : file("${local.directory_config}/${f}")])
  }
}

resource "kubernetes_config_map" "taxonomy-api-config-map" {
  metadata {
    name = "taxonomy-api-config"
  }

  data = {
    NEW_URL_SEPARATOR = "true"
  }
}
