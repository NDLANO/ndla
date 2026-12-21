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
      local = local.s3_aws_credentials_object,
      test = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
      staging = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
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

  data = merge(
    {},
    lookup({
      test = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
      staging = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "draft-api-config-map" {
  metadata {
    name = "draft-api-config"
  }

  data = merge(
    {},
    lookup({
      local = local.s3_aws_credentials_object,
      test = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
      staging = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "oembed-proxy-config-map" {
  metadata {
    name = "oembed-proxy-config"
  }

  data = merge(
    {},
    lookup({
      test = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
      staging = {
        NDLA_H5P_ADDRESS = "https://${local.host_helpers.edlib}"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = merge(
    {
      EDITORIAL_FRONTEND_PORT   = "3000"
      NORGESFILM_NEW_URL        = "true"
      ENABLE_H5P_COPY           = "true"
      NDLA_AI_MODEL_REGION      = local.environment.aws_region
      NDLA_AI_MODEL_ID          = local.environment.bedrock-model.model_id
      TRANSCRIBE_FILE_S3_BUCKET = local.environment.transcription-s3-bucket-name
      H5PMETA_ENABLED           = "false"
      ENABLE_SENTRY             = "true"
    },
    lookup({
      test = {
        H5PMETA_ENABLED = "true",
        H5P_API_URL     = "https://${local.host_helpers.edlib}"
      }
      staging = {
        H5P_API_URL = "https://${local.host_helpers.edlib}"
      }
      local = {
        H5PMETA_ENABLED = "true"
        ENABLE_SENTRY   = "false"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "graphql-api-config-map" {
  metadata {
    name = "graphql-api-config"
  }

  data = merge({
    IP_RANGES = join(
      ";",
      [
        for name, region in local.environment.registered-region-cidr-map :
        "${name}=${join(",", region.cidrs)}"
      ]
    )
    },
    lookup({
      test = {
        H5P_HOST = "https://${local.host_helpers.edlib}"
      }
      staging = {
        H5P_HOST = "https://${local.host_helpers.edlib}"
      }
    }, var.env_name, {}),
  )
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = merge(
    {
      NDLA_FRONTEND_PORT           = "3000"
      NDLA_RESTRICTED_REGION_CIDRS = local.restricted_region_to_cidr_list_json
      ARENA_DOMAIN                 = local.environment.nodebb-url
      AUTOLOGIN_COOKIE_ENABLED     = "false"
      ENABLE_DIALOG_API_START      = "2026-12-28T00:00:00+01:00"
      ENABLE_DIALOG_API_END        = "2027-01-04T00:00:00+01:00"
      ENABLE_SENTRY                = "true"
      ENABLE_QUIZ                  = "true"
    },
    lookup({
      test = {
        AUTOLOGIN_COOKIE_ENABLED = "true"
      }
      staging = {
      }
      local = {
        AUTOLOGIN_COOKIE_ENABLED = "true"
        NDLA_API_URL             = "https://api.local.ndla.no"
        ENABLE_SENTRY            = "false"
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
    SERVICE = "ndla-taxonomy-${var.env_name}"
  }
}

resource "kubernetes_config_map" "edlib-hub-config-map" {
  count = var.enable_edlib ? 1 : 0
  metadata {
    name = "edlib-hub-config"
  }

  data = {
    APP_NAME  = "NDLA ${var.env_name} Edlib"
    APP_URL   = "https://${local.host_helpers.edlib_hub}"
    APP_DEBUG = var.env_name != "prod" ? "true" : "false"

    AWS_DEFAULT_REGION = "eu-west-1"

    HTTPS = "1"

    CONTENTAUTHOR_HOST = local.host_helpers.edlib_ca

    LOG_CHANNEL             = "stack"
    LOG_STACK_CHANNELS      = "single,syslog,stderr"
    LOG_LEVEL               = var.env_name == "prod" ? "info" : "debug"
    LOG_STDERR_FORMATTER    = "App\\Logging\\JsonFormatter"
    NGINX_ACCESS_LOG_FORMAT = "json"

    DB_CONNECTION = "pgsql"

    CACHE_DRIVER     = "redis"
    QUEUE_CONNECTION = "redis"
    REDIS_CLIENT     = "phpredis"
    SCOUT_DRIVER     = "meilisearch"
    SESSION_DRIVER   = "redis"

    FILESYSTEM_DISK  = var.env_name == "local" ? "local" : "s3"
    FILESYSTEM_CLOUD = var.env_name == "local" ? "local" : "s3"

    NDLA_LEGACY_CONTENTAUTHOR_HOST     = local.host_helpers.edlib_ca
    NDLA_LEGACY_DOMAIN                 = local.host_helpers.edlib
    NDLA_LEGACY_PUBLIC_KEY_OR_JWKS_URI = replace("https://ndla-${var.env_name}.eu.auth0.com/.well-known/jwks.json", "-prod", "")

    FEATURE_CA_CONTENT_TYPE_DISPLAY   = "h5p_title"
    FEATURE_NOINDEX                   = var.env_name == "prod" ? "false" : "true"
    FEATURE_RESET_PASSWORD_ENABLED    = "false"
    FEATURE_SIGNUP_ENABLED            = "false"
    FEATURE_SOCIAL_USERS_ARE_VERIFIED = "true"
    FEATURE_LIST_POLLING_INTERVAL     = "30s"
    FEATURE_DETAILS_POLLING_INTERVAL  = "30s"

  }
}

resource "kubernetes_config_map" "edlib-contentauthor-config-map" {
  count = var.enable_edlib ? 1 : 0
  metadata {
    name = "edlib-contentauthor-config"
  }

  data = {
    # APP_NAME      = "NDLA ${var.env_name} Content Author"
    APP_URL       = "https://${local.host_helpers.edlib_ca}"
    APP_LOG_LEVEL = "debug"

    APP_ENV   = var.env_name == "prod" ? "production" : var.env_name
    APP_DEBUG = var.env_name != "prod" ? "true" : "false"

    AWS_DEFAULT_REGION = "eu-west-1"
    CDN_WITH_PREFIX    = replace("https://cdn.${var.env_name}.ndla.no", "prod.", "")

    LOG_CHANNEL             = "stack"
    LOG_STACK_CHANNELS      = "single,syslog,stderr"
    LOG_LEVEL               = var.env_name == "prod" ? "info" : "debug"
    LOG_STDERR_FORMATTER    = "App\\Logging\\JsonFormatter"
    NGINX_ACCESS_LOG_FORMAT = "json"

    DB_CONNECTION     = "mysql"
    CACHE_DRIVER      = "redis"
    FILESYSTEM_DRIVER = var.env_name == "local" ? "local" : "s3"

    H5P_ADAPTER                      = "ndla"
    H5P_CKEDITOR_TEXT_PART_LANGUAGES = "en,nb,nn,es,sma,sme,uk,de,zh"
    H5P_CROSSORIGIN                  = "true"
    H5P_CROSSORIGIN_REGEXP           = "^(https?:)?//([a-z0-9-]+\\.)*ndla\\.no($|/)"
    H5P_DEFAULT_EXPORT_OPTION        = 3
    H5P_DEFAULT_SHARE_SETTING        = "share"
    H5P_DQ_DISABLE_FULLSCREEN        = "true"
    H5P_IS_HUB_ENABLED               = "true"
    H5P_OVERRIDE_DISABLE_SETTING     = "4"
    H5P_SAVE_FREQUENCY               = "false"

    H5P_TRANSLATOR = "nynorskroboten"

    H5P_VIDEO_ADAPTER       = "ndla"
    NDLA_H5P_VIDEO_URL      = "https://cms.api.brightcove.com"
    NDLA_H5P_VIDEO_AUTH_URL = "https://oauth.brightcove.com/v4/access_token"

    H5P_IMAGE_ADAPTER               = "ndla"
    NDLA_H5P_IMAGE_URL              = "https://api.${replace("${var.env_name}.ndla.no", "prod.", "")}"
    NDLA_H5P_IMAGE_PROPERTIES_WIDTH = "1920"

    H5P_AUDIO_ADAPTER  = "ndla"
    NDLA_H5P_AUDIO_URL = "https://api.${replace("${var.env_name}.ndla.no", "prod.", "")}"

    IMPORT_USERID = "ndlauser"

    ENABLE_LICENSING            = "false"
    FEATURE_ENABLE_USER_PUBLISH = "true"
    FEATURE_LINEAR_VERSIONING   = "true"
  }
}
