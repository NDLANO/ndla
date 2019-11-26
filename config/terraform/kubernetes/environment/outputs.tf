output "aws_region" {
  value = local.aws_region
}

output "route53_zone_name" {
  value = aws_route53_zone.public.name
}

output "route53_zone_id" {
  value = aws_route53_zone.public.id
}

output "route53_env_zone_id" {
  value = aws_route53_zone.env-ndla-no[0].id
}

output "route53_name_servers" {
  value = aws_route53_zone.public.name_servers
}

output "route53_delegation_set_id" {
  value = aws_route53_delegation_set.main.id
}

output "elb_route53_zone_ids" {
  description = "A map of elb route53 zone ids based on aws region"
  value       = local.elb_route_53_zone_ids
}

output "public_services_hostnames" {
  description = "A map of internet-facing service hostnames"
  value = {
    ingress_controller = var.ingress_domain_name
  }
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = local.cluster_name
}

# All elasticsearch endpoints must be added to this map in order for kubernetes configmaps to be automatically generated
output "elasticsearch_hostnames-old" {
  value = {
    "image-api"        = module.image-api-elasticsearch.old-endpoint
    "audio-api"        = module.audio-api-elasticsearch.old-endpoint
    "learningpath-api" = module.learningpath-api-elasticsearch.old-endpoint
    "listing-api"      = module.listing-api-elasticsearch.old-endpoint
    "draft-api"        = module.draft-api-elasticsearch.old-endpoint
    "article-api"      = module.article-api-elasticsearch.old-endpoint
    "search-api"       = module.search-api-elasticsearch.old-endpoint
    "concept-api"      = module.concept-api-elasticsearch.old-endpoint
  }
}

output "elasticsearch_hostnames" {
  value = {
    "image-api"        = module.image-api-elasticsearch.endpoint
    "audio-api"        = module.audio-api-elasticsearch.endpoint
    "learningpath-api" = module.learningpath-api-elasticsearch.endpoint
    "listing-api"      = module.listing-api-elasticsearch.endpoint
    "draft-api"        = module.draft-api-elasticsearch.endpoint
    "article-api"      = module.article-api-elasticsearch.endpoint
    "search-api"       = module.search-api-elasticsearch.endpoint
    "concept-api"      = module.concept-api-elasticsearch.endpoint
  }
}

# All database configurations must be added to this map in order for kubernetes secrets to be automatically generated
output "postgres_configs" {
  value = {
    "api-gateway"      = module.api-gateway-postgres.database-details
    "image-api"        = module.image-api-postgres.database-details
    "audio-api"        = module.audio-api-postgres.database-details
    "learningpath-api" = module.learningpath-api-postgres.database-details
    "listing-api"      = module.listing-api-postgres.database-details
    "draft-api"        = module.draft-api-postgres.database-details
    "article-api"      = module.article-api-postgres.database-details
    "frontpage-api"    = module.frontpage-api-postgres.database-details
    "concept-api"      = module.concept-api-postgres.database-details
  }
}

output "api_gateway_redis_host" {
  description = "Host for redis used for api-gateway redis"
  value       = aws_elasticache_cluster.api_gateway_redis.cache_nodes[0].address
}

