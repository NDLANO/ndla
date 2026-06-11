locals {
  env_name = "local"


  environment = {
    postgres_configs                       = local.local_postgres_configs
    article-api-attachments-s3-bucket-name = "local.article-attachments.ndla"
    audio-api-s3-bucket-name               = "local.audio.ndla"
    transcription-s3-bucket-name           = "local.transcribe.ndla"
    transcription-s3-bucket-region         = "eu-west-1"
    audio-api-s3-bucket-region             = "eu-west-1"
    image-api-s3-bucket-name               = "local.images.ndla"
    image_api_cloudfront_domain            = "images.test.ndla.no"
    image_api_cloudfront_distribution_id   = "E1NOIP2VEJEIRG"
    api_gateway_redis_host                 = "valkey"
    valkey_cache_address                   = "valkey"
    valkey_cache_port                      = local.local_valkey_port
    nodebb-url                             = "localhost"
    aws_region                             = "eu-west-1"
    bedrock-model = {
      model_id = "mock-bedrock-model-id"
    }
    bedrock-user = {
      access_key_id     = "mock"
      access_key_secret = "mock"
    }

    registered-region-cidr-map = {
      "Oslo" = {
        restrict = true
        cidrs = [
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***",
          "***REMOVED***"
        ]
      }
      "Akershus" = {
        cidrs = ["***REMOVED***"]
      },
      "Vestland" = {
        cidrs = [
          "***REMOVED***",
          "***REMOVED***"
        ]
      }
    }
  }

}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name


  enable_bookstack = false
  enable_matomo    = false
  enable_nodebb    = false
  elasticsearch    = false

  # This doesn't matter when using local k3d
  max_cluster_nodes = null


  num_pod_replica_overrides = {
    api-documentation  = { min = 1, max = 1 }
    article-api        = { min = 1, max = 1 }
    audio-api          = { min = 1, max = 1 }
    concept-api        = { min = 1, max = 1 }
    draft-api          = { min = 1, max = 1 }
    editorial-frontend = { min = 1, max = 1 }
    frontpage-api      = { min = 1, max = 1 }
    graphql-api        = { min = 1, max = 1 }
    image-api          = { min = 1, max = 1 }
    image-api-raw      = { min = 1, max = 1 }
    learningpath-api   = { min = 1, max = 1 }
    myndla-api         = { min = 1, max = 1 }
    ndla-frontend      = { min = 1, max = 1 }
    nodebb-replicas    = { min = 1, max = 1 }
    oembed-proxy       = { min = 1, max = 1 }
    search-api         = { min = 1, max = 1 }
    taxonomy-api       = { min = 1, max = 1 }
  }

  fallback-environment = local.environment
  enable_kgateway      = true
}
