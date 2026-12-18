# All elasticsearch endpoints must be added to this map in order for kubernetes configmaps to be automatically generated
output "elasticsearch_hostnames" {
  value = local.is_aws ? {
    "article-api"      = module.shared-elasticsearch[0].endpoint
    "audio-api"        = module.shared-elasticsearch[0].endpoint
    "concept-api"      = module.shared-elasticsearch[0].endpoint
    "draft-api"        = module.shared-elasticsearch[0].endpoint
    "image-api"        = module.shared-elasticsearch[0].endpoint
    "learningpath-api" = module.shared-elasticsearch[0].endpoint
    "search-api"       = module.shared-elasticsearch[0].endpoint
  } : {}
}
