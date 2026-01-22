# All elasticsearch endpoints must be added to this map in order for kubernetes configmaps to be automatically generated
output "elasticsearch_hostnames" {
  value = local.is_aws ? {
    "article-api"      = module.article-api-multi-elasticsearch.0.endpoint
    "audio-api"        = module.audio-api-multi-elasticsearch.0.endpoint
    "concept-api"      = module.concept-api-multi-elasticsearch.0.endpoint
    "draft-api"        = module.draft-api-multi-elasticsearch.0.endpoint
    "image-api"        = module.image-api-multi-elasticsearch.0.endpoint
    "learningpath-api" = module.learningpath-api-multi-elasticsearch.0.endpoint
    "search-api"       = module.search-api-multi-elasticsearch.0.endpoint
  } : {}
}

output "helm_repositories" {
  value = local.helm_repositories
}

