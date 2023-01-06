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
  value = join(" ", aws_route53_zone.env-ndla-no.*.id)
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

output "static_cloudfront_domain_name" {
  value = module.static-host-with-ftp.cloudfront_domain_name
}

output "static_cloudfront_hosted_zone_id" {
  value = module.static-host-with-ftp.cloudfront_hosted_zone_id
}

output "static_transfer_server_endpoint" {
  value = module.static-host-with-ftp.transfer_server_endpoint
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = local.cluster_name
}

output "helm_repositories" {
  value = local.helm_repositories
}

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

# All database configurations must be added to this map in order for kubernetes secrets to be automatically generated
output "postgres_configs" {
  sensitive = true
  value = {
    "api-gateway"      = module.api-gateway-postgres.database-details
    "article-api"      = module.article-api-postgres.database-details
    "audio-api"        = module.audio-api-postgres.database-details
    "concept-api"      = module.concept-api-postgres.database-details
    "draft-api"        = module.draft-api-postgres.database-details
    "frontpage-api"    = module.frontpage-api-postgres.database-details
    "image-api"        = module.image-api-postgres.database-details
    "learningpath-api" = module.learningpath-api-postgres.database-details
    "taxonomy-api"     = module.taxonomy-api-postgres.database-details
  }
}

output "api_gateway_redis_host" {
  description = "Host for redis used for api-gateway redis"
  value       = aws_elasticache_cluster.api_gateway_redis.cache_nodes[0].address
}

output "kubernetes_provider_info" {
  description = "Info to use with kubernetes providers"
  value = {
    config_path            = "kubeconfig_${var.env_name}-eks-cluster"
    config_context         = var.env_name
    host                   = data.aws_eks_cluster.cluster.endpoint
    cluster_ca_certificate = base64decode(data.aws_eks_cluster.cluster.certificate_authority.0.data)
    token                  = data.aws_eks_cluster_auth.cluster.token
  }

}

output "matomo-persistent-volume_id" {
  description = "ID of the matomo-persistent-volume ID for the kubernetes deployment mount"
  value = module.matomo-mysql.aws_ebs_volume.matomo-persistent-volume.id
}

output "redis_cache_address" {
  description = "Output of the redis_cache node address"
  value = aws_elasticache_cluster.backend-redis.cache_nodes[0].address
}

output "redis_cache_port" {
  description = "Output of the redis_cache node port"
  value = aws_elasticache_cluster.backend-redis.cache_nodes[0].port
}