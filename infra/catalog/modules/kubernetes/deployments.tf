locals {
  deployment_count         = 1
  deployment_service_count = 1
  cronjob_count            = 1
  cronjob_suspend          = var.env_name == "local"

  ecr_repository = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"

  # Reindexes all the search indexes of an API, and reports failures to Slack
  index_cronjob = {
    schedule         = "0 3 * * *"
    env_from_secrets = ["cronjob-index-search-api-secrets"]
    env = [
      {
        name  = "SLACK_ERROR_ENABLED"
        value = "true"
      },
    ]
  }

  kubernetes_resource_defaults = {
    "api-documentation" = {
      limits = {
        memory = "256Mi"
      }
      requests = {
        cpu    = "5m"
        memory = "256Mi"
      }
    }
    "article-api" = {
      limits = {
        memory = "6Gi"
      }
      requests = {
        cpu    = "40m"
        memory = "6Gi"
      }
    }
    "audio-api" = {
      limits = {
        memory = "1Gi"
      }
      requests = {
        cpu    = "40m"
        memory = "1Gi"
      }
    }
    "concept-api" = {
      limits = {
        memory = "1Gi"
      }
      requests = {
        cpu    = "40m"
        memory = "1Gi"
      }
    }
    "draft-api" = {
      limits = {
        memory = "6Gi"
      }
      requests = {
        cpu    = "30m"
        memory = "6Gi"
      }
    }
    "editorial-frontend" = {
      limits = {
        memory = "512Mi"
      }
      requests = {
        cpu    = "40m"
        memory = "512Mi"
      }
    }
    "frontpage-api" = {
      limits = {
        memory = "512Mi"
      }
      requests = {
        cpu    = "100m"
        memory = "512Mi"
      }
    }
    "graphql-api" = {
      limits = {
        memory = "2Gi"
      }
      requests = {
        cpu    = "60m"
        memory = "2Gi"
      }
    }
    "image-api" = {
      limits = {
        memory = "15Gi"
      }
      requests = {
        cpu    = "1200m"
        memory = "15Gi"
      }
    }
    "learningpath-api" = {
      limits = {
        memory = "768Mi"
      }
      requests = {
        cpu    = "40m"
        memory = "768Mi"
      }
    }
    "mcp-server" = {
      limits = {
        memory = "512Mi"
      }
      requests = {
        cpu    = "20m"
        memory = "512Mi"
      }
    }
    "myndla-api" = {
      limits = {
        memory = "768Mi"
      }
      requests = {
        cpu    = "100m"
        memory = "768Mi"
      }
    }
    "ndla-frontend" = {
      limits = {
        memory = "1Gi"
      }
      requests = {
        cpu    = "300m"
        memory = "1Gi"
      }
    }
    "oembed-proxy" = {
      limits = {
        memory = "512Mi"
      }
      requests = {
        cpu    = "40m"
        memory = "512Mi"
      }
    }
    "search-api" = {
      limits = {
        memory = "8G"
      }
      requests = {
        cpu    = "200m"
        memory = "8G"
      }
    }
    "taxonomy-api" = {
      limits = {
        memory = "6G"
      }
      requests = {
        cpu    = "200m"
        memory = "6G"
      }
    }
    "edlib-hub" = {
      limits = {
        memory = "2Gi"
      }
      requests = {
        cpu    = "60m"
        memory = "2Gi"
      }
    }
    "edlib-contentauthor" = {
      limits = {
        memory = "2Gi"
      }
      requests = {
        cpu    = "60m"
        memory = "2Gi"
      }
    }
  }

  # Resource requirements are mostly skipped for the local environment to avoid
  # forcing limits when running against k3d or other lightweight setups.
  local_memory_limits = {
    "search-api"   = "3Gi"
    "taxonomy-api" = "3Gi"
    "article-api"  = "1Gi"
    "draft-api"    = "1Gi"
  }
  kubernetes_resources = {
    for name, values in local.kubernetes_resource_defaults :
    name => var.env_name == "local" ? {
      limits   = try({ memory = local.local_memory_limits[name] }, null)
      requests = null
    } : values
  }

  component_names = {
    api_documentation   = "api-documentation"
    article_api         = "article-api"
    audio_api           = "audio-api"
    concept_api         = "concept-api"
    draft_api           = "draft-api"
    editorial_frontend  = "editorial-frontend"
    frontpage_api       = "frontpage-api"
    graphql_api         = "graphql-api"
    image_api           = "image-api"
    learningpath_api    = "learningpath-api"
    mcp_server          = "mcp-server"
    myndla_api          = "myndla-api"
    ndla_frontend       = "ndla-frontend"
    oembed_proxy        = "oembed-proxy"
    search_api          = "search-api"
    taxonomy_api        = "taxonomy-api"
    edlib_contentauthor = "edlib-contentauthor"
    edlib_hub           = "edlib-hub"
    edlib               = "edlib"
  }
}
