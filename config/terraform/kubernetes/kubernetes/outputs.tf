# All elasticsearch endpoints must be added to this map in order for kubernetes configmaps to be automatically generated
output "elasticsearch_hostnames" {
  value = {
    "article-api"      = module.article-api-multi-elasticsearch.endpoint
    "audio-api"        = module.audio-api-multi-elasticsearch.endpoint
    "concept-api"      = module.concept-api-multi-elasticsearch.endpoint
    "draft-api"        = module.draft-api-multi-elasticsearch.endpoint
    "image-api"        = module.image-api-multi-elasticsearch.endpoint
    "learningpath-api" = module.learningpath-api-multi-elasticsearch.endpoint
    "search-api"       = module.search-api-multi-elasticsearch.endpoint
  }
}

output "helm_repositories" {
  value = local.helm_repositories
}

output "matomo-persistent-volume_id" {
  description = "ID of the matomo-persistent-volume ID for the kubernetes deployment mount"
  value = module.matomo-mysql.aws_ebs_volume.matomo-persistent-volume.id
}
