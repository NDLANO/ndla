data "external" "aws_credentials" {
  count = var.env_name == "local" ? 1 : 0
  program = [
    "sh",
    "-c",
    "aws configure export-credentials | jq 'del(.Version)'",
  ]
}

locals {
  s3_aws_credentials_object = var.env_name == "local" ? {
    AWS_ACCESS_KEY_ID     = data.external.aws_credentials[0].result.AccessKeyId
    AWS_SECRET_ACCESS_KEY = data.external.aws_credentials[0].result.SecretAccessKey
    AWS_REGION            = "eu-central-1"
  } : {}

  restricted_region_to_cidr_list_json = jsonencode({
    for region, config in local.environment.registered-region-cidr-map :
    region => config.cidrs
    if lookup(config, "restrict", false)
  })
}

resource "kubernetes_config_map" "article-api-config-map" {
  metadata {
    name = "article-api-config"
  }

  data = merge(
    {},
    lookup({
      local = local.s3_aws_credentials_object
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "audio-api-config-map" {
  metadata {
    name = "audio-api-config"
  }

  data = merge(
    {
      TRANSCRIBE_FILE_S3_BUCKET        = local.environment.transcription-s3-bucket-name
      TRANSCRIBE_FILE_S3_BUCKET_REGION = local.environment.transcription-s3-bucket-region
    },
    lookup({
      local = merge(
        {
          AUDIO_FILE_S3_BUCKET        = try(local.environment.audio-api-s3-bucket-name, null)
          AUDIO_FILE_S3_BUCKET_REGION = try(local.environment.audio-api-s3-bucket-region, null)
        },
        local.s3_aws_credentials_object,
      )
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "concept-api-config-map" {
  metadata {
    name = "concept-api-config"
  }

  data = {}
}

resource "kubernetes_config_map" "draft-api-config-map" {
  metadata {
    name = "draft-api-config"
  }

  data = merge(
    {},
    lookup({
      local = local.s3_aws_credentials_object
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = merge(
    {
      ENABLE_H5P_COPY           = "true"
      NDLA_AI_MODEL_REGION      = local.environment.aws_region
      NDLA_AI_MODEL_ID          = local.environment.bedrock-model.model_id
      NDLA_AI_SECRET_ID         = local.environment.bedrock-user.access_key_id
      NDLA_AI_SECRET_KEY        = local.environment.bedrock-user.access_key_secret
      TRANSCRIBE_FILE_S3_BUCKET = local.environment.transcription-s3-bucket-name
      H5PMETA_ENABLED           = "false"
    },
    lookup({
      test = {
        H5PMETA_ENABLED = "true"
      }
      local = {
        H5PMETA_ENABLED = "true"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "graphql-api-config-map" {
  metadata {
    name = "graphql-api-config"
  }

  data = {
    IP_RANGES = join(
      ";",
      [
        for name, region in local.environment.registered-region-cidr-map :
        "${name}=${join(",", region.cidrs)}"
      ]
    )
  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = merge(
    {
      NDLA_RESTRICTED_REGION_CIDRS = local.restricted_region_to_cidr_list_json
      ARENA_DOMAIN                 = local.environment.nodebb-url
      AUTOLOGIN_COOKIE_ENABLED     = "false"
      ALL_RESOURCE_TYPES_ENABLED   = "true"
      RUN_WITH_OLD_TAXONOMY_API    = "false"
    },
    lookup({
      test = {
        AUTOLOGIN_COOKIE_ENABLED = "true"
      }
      staging = {
        RUN_WITH_OLD_TAXONOMY_API = "true"
      }
      prod = {
        RUN_WITH_OLD_TAXONOMY_API = "true"
      }
      local = {
        AUTOLOGIN_COOKIE_ENABLED = "true"
        NDLA_API_URL             = "https://api.local.ndla.no"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "image-api-config-map" {
  metadata {
    name = "image-api-config"
  }

  data = merge(
    {
      IMAGE_SCALING_ULTRA_MIN_SIZE         = "400"
      IMAGE_API_CLOUDFRONT_DISTRIBUTION_ID = local.environment.image_api_cloudfront_distribution_id
    },
    lookup({
      local = merge(
        { IMAGE_FILE_S3_BUCKET_REGION = "eu-central-1" },
        local.s3_aws_credentials_object,
      )
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "taxonomy-api-config-map" {
  metadata {
    name = "taxonomy-api-config"
  }

  data = {
    // TODO: Remove this once the image in prod is updated to use `JAVA_OPTS`
    HEAPSPACE_MAX = "4G"
  }
}
