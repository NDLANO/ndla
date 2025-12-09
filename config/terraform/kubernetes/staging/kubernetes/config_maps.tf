locals {
  directory_config = "${path.cwd}/Kong"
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
    TRANSCRIBE_FILE_S3_BUCKET        = local.environment.transcription-s3-bucket-name
    TRANSCRIBE_FILE_S3_BUCKET_REGION = local.environment.transcription-s3-bucket-region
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
    H5PMETA_ENABLED           = "false"
    ENABLE_H5P_COPY           = "true"
    NDLA_AI_MODEL_REGION      = local.environment.aws_region
    NDLA_AI_MODEL_ID          = local.environment.bedrock-model.model_id
    NDLA_AI_SECRET_ID         = local.environment.bedrock-user.access_key_id
    NDLA_AI_SECRET_KEY        = local.environment.bedrock-user.access_key_secret
    TRANSCRIBE_FILE_S3_BUCKET = local.environment.transcription-s3-bucket-name
  }
}

resource "kubernetes_config_map" "graphql-api-config-map" {
  metadata {
    name = "graphql-api-config"
  }

  data = {
    IP_RANGES = "oslo=***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***,***REMOVED***;akershus=***REMOVED***;vestland=***REMOVED***,***REMOVED***"
  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = {
    AUTOLOGIN_COOKIE_ENABLED   = "false"
    ALL_RESOURCE_TYPES_ENABLED = "true"
    ARENA_DOMAIN               = local.environment.nodebb-url
  }
}

resource "kubernetes_config_map" "image-api-config-map" {
  metadata {
    name = "image-api-config"
  }

  data = {
    IMAGE_SCALING_ULTRA_MIN_SIZE = "400"
    IMAGE_API_CLOUDFRONT_DOMAIN  = "https://images.staging.ndla.no"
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
