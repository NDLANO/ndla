data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

data "onepassword_item" "registered_region_cidrs" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "REGISTERED_REGION_CIDRS"
}

locals {
  env_name        = "local"
  dns_root_domain = "local.ndla.no"
  region_cidrs    = jsondecode(nonsensitive(data.onepassword_item.registered_region_cidrs.note_value))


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
    "edlib-data" = {
      valkey = {
        host = "valkey"
        port = local.local_valkey_port
      }
      contentauthor = {
        s3_bucket_name = "local.h5p-contentauthor.ndla"
        database       = local.local_mysql_config
        storage        = kubernetes_persistent_volume_claim_v1.edlib-contentauthor-h5p-storage.metadata[0].name
      }
      hub = {
        s3_bucket_name = "local.h5p-hub.ndla"
      }
      meilisearch = {
        volume_id         = ""
        master_key        = "MASTER_KEY"
        availability_zone = ""
      }
    }

    registered-region-cidr-map = {
      "Oslo" = {
        restrict = true
        cidrs    = local.region_cidrs["Oslo"]
      }
      "Akershus" = {
        cidrs = local.region_cidrs["Akershus"]
      },
      "Vestland" = {
        cidrs = local.region_cidrs["Vestland"]
      }
    }
  }

}

resource "kubernetes_persistent_volume_claim_v1" "meilisearch-volume-claim" {
  metadata {
    name      = "meilisearch"
    namespace = "default"
  }
  spec {
    access_modes       = ["ReadWriteOnce"]
    storage_class_name = "local-path"
    resources {
      requests = {
        storage = "1Gi"
      }
    }
  }
  wait_until_bound = false
}

# Without this PVC, local H5P libraries are lost on restart (full re-install).
resource "kubernetes_persistent_volume_claim_v1" "edlib-contentauthor-h5p-storage" {
  metadata {
    name      = "edlib-contentauthor-h5p-storage"
    namespace = "default"
  }
  spec {
    access_modes       = ["ReadWriteOnce"]
    storage_class_name = "local-path"
    resources {
      requests = {
        storage = "2Gi"
      }
    }
  }
  wait_until_bound = false
}

module "platform" {
  source          = "../../../catalog/modules/platform"
  env_name        = local.env_name
  dns_root_domain = local.dns_root_domain
}

variable "enable_monolith" {
  description = "Run the backend apis as one monolith pod. Build its image first with `ndla deploy k3d-ndlalocal monolith`."
  type        = bool
  default     = false
}

module "kubernetes" {
  source          = "../../../catalog/modules/kubernetes"
  depends_on      = [module.platform]
  env_name        = local.env_name
  dns_root_domain = local.dns_root_domain


  enable_bookstack  = false
  enable_matomo     = false
  enable_nodebb     = false
  elasticsearch     = false
  enable_edlib      = false
  enable_mcp_server = true
  enable_monolith   = var.enable_monolith

  kgateway = module.platform.kgateway

  num_pod_replica_overrides = {
    api-documentation          = { min = 1, max = 1 }
    article-api                = { min = 1, max = 1 }
    audio-api                  = { min = 1, max = 1 }
    concept-api                = { min = 1, max = 1 }
    draft-api                  = { min = 1, max = 1 }
    editorial-frontend         = { min = 1, max = 1 }
    frontpage-api              = { min = 1, max = 1 }
    graphql-api                = { min = 1, max = 1 }
    image-api                  = { min = 1, max = 1 }
    learningpath-api           = { min = 1, max = 1 }
    mcp-server                 = { min = 1, max = 1 }
    myndla-api                 = { min = 1, max = 1 }
    ndla-frontend              = { min = 1, max = 1 }
    nodebb-replicas            = { min = 1, max = 1 }
    oembed-proxy               = { min = 1, max = 1 }
    search-api                 = { min = 1, max = 1 }
    taxonomy-api               = { min = 1, max = 1 }
    edlib-hub                  = { min = 1, max = 1 }
    edlib-contentauthor        = { min = 1, max = 1 }
    edlib-hub-worker           = { min = 1, max = 1 }
    edlib-contentauthor-worker = { min = 1, max = 1 }
  }

  environment = local.environment
}
