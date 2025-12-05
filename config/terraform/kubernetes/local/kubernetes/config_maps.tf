# TODO: The things should probably be a part of the kubernetes module, but for now they are here
#       because the other environments define them locally in the <env>/kubernetes module.

locals {
  s3_aws_credentials_object = {
    AWS_ACCESS_KEY_ID     = data.external.aws_credentials.result.AccessKeyId
    AWS_SECRET_ACCESS_KEY = data.external.aws_credentials.result.SecretAccessKey
    AWS_REGION            = "eu-central-1"
  }
}

resource "kubernetes_config_map" "article-api-config-map" {
  metadata {
    name = "article-api-config"
  }

  data = local.s3_aws_credentials_object
}

resource "kubernetes_config_map" "audio-api-config-map" {
  metadata {
    name = "audio-api-config"
  }

  data = merge({
    TRANSCRIBE_FILE_S3_BUCKET        = local.environment.transcription-s3-bucket-name
    TRANSCRIBE_FILE_S3_BUCKET_REGION = local.environment.transcription-s3-bucket-region
    AUDIO_FILE_S3_BUCKET             = local.environment.audio-api-s3-bucket-name
    AUDIO_FILE_S3_BUCKET_REGION      = local.environment.audio-api-s3-bucket-region
  }, local.s3_aws_credentials_object)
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

  data = local.s3_aws_credentials_object
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = {
    H5PMETA_ENABLED           = "true"
    ENABLE_H5P_COPY           = "true"
    ENABLE_LEARNINGPATH       = "true"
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
  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = {
    ENABLE_NEW_ABOUT_PAGE    = "true"
    AUTOLOGIN_COOKIE_ENABLED = "true"
    QUICKLINKS_ENABLED       = "true"
    ARENA_DOMAIN             = local.environment.nodebb-url
    NDLA_API_URL             = "https://api.local.ndla.no"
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

resource "kubernetes_config_map" "image-api-config-map" {
  metadata {
    name = "image-api-config"
  }

  data = merge({
    IMAGE_FILE_S3_BUCKET_REGION = "eu-central-1"
  }, local.s3_aws_credentials_object)
}

resource "kubernetes_config_map" "coredns-custom" {
  metadata {
    name      = "coredns-custom"
    namespace = "kube-system"
  }

  data = {
    "rewrite-local-ndla.server" = <<-EOT
      local.ndla.no {
        log
        rewrite name local.ndla.no host.k3d.internal
        forward . 127.0.0.1
      }
      api.local.ndla.no {
        log
        rewrite name api.local.ndla.no host.k3d.internal
        forward . 127.0.0.1
      }
    EOT
  }
}


data "external" "aws_credentials" {
  program = ["sh", "-c", "aws configure export-credentials | jq 'del(.Version)'"]
}
