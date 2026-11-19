# All elasticsearch endpoints must be added to this map in order for kubernetes configmaps to be automatically generated
output "elasticsearch_hostnames" {
  value = local.is_aws ? {
    "article-api"      = try(module.article-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "audio-api"        = try(module.audio-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "concept-api"      = try(module.concept-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "draft-api"        = try(module.draft-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "image-api"        = try(module.image-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "learningpath-api" = try(module.learningpath-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
    "search-api"       = try(module.search-api-multi-elasticsearch[0].endpoint, module.shared-elasticsearch[0].endpoint)
  } : {}
}

