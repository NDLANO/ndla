output "aws_region" {
  value = local.aws_region
}

output "route53_zone_name" {
  value = aws_route53_zone.env-ndla-no.*.name
}

output "route53_env_zone_id" {
  value = join(" ", aws_route53_zone.env-ndla-no.*.id)
}

output "route53_name_servers" {
  value = aws_route53_zone.env-ndla-no.*.name_servers
}

output "route53_delegation_set_id" {
  value = aws_route53_delegation_set.main.id
}

output "elb_route53_zone_ids" {
  description = "A map of elb route53 zone ids based on aws region"
  value       = local.elb_route_53_zone_ids
}

output "auth0_login_url" {
  value = join("", aws_route53_record.auth0_login_domain.*.fqdn)
}

output "public_services_hostnames" {
  description = "A map of internet-facing service hostnames"
  value = {
    ingress_controller = var.ingress_domain_name
  }
}

output "frontend_cloudfront" {
  description = "CloudFront distribution details for the public frontend when enabled"
  value = try(aws_cloudfront_distribution.frontend[0].domain_name, null) != null ? {
    domain_name    = aws_cloudfront_distribution.frontend[0].domain_name
    hosted_zone_id = aws_cloudfront_distribution.frontend[0].hosted_zone_id
  } : null
}

output "static_cloudfront_domain_name" {
  value = module.static-host-with-ftp.cloudfront_domain_name
}

output "static_cloudfront_hosted_zone_id" {
  value = module.static-host-with-ftp.cloudfront_hosted_zone_id
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = local.cluster_name
}

output "kubernetes_version" {
  value = local.kubernetes_version
}

output "cluster_node_subnet_ids" {
  description = "IDs for the private subnets used by the EKS cluster nodes"
  value       = local.worker_private_subnets
}

output "karpenter_interruption_queue" {
  description = "Name of the interruption SQS queue for Karpenter"
  value       = module.karpenter.queue_name
}

output "karpenter_controller_iam_role_arn" {
  description = "IAM role ARN for the Karpenter controller"
  value       = module.karpenter.iam_role_arn
}

# All database configurations must be added to this map in order for kubernetes secrets to be automatically generated
output "postgres_configs" {
  sensitive = true
  value = {
    "article-api"      = module.article-api-postgres.database-details
    "audio-api"        = module.audio-api-postgres.database-details
    "concept-api"      = module.concept-api-postgres.database-details
    "draft-api"        = module.draft-api-postgres.database-details
    "frontpage-api"    = module.frontpage-api-postgres.database-details
    "image-api"        = module.image-api-postgres.database-details
    "learningpath-api" = module.learningpath-api-postgres.database-details
    "taxonomy-api"     = module.taxonomy-api-postgres.database-details
    "myndla-api"       = module.myndla-api-postgres.database-details
    "nodebb"           = try(module.nodebb-postgres[0].database-details, null)
  }
}

output "api_gateway_redis_host" {
  description = "Host for redis used for api-gateway redis"
  value       = aws_elasticache_cluster.api_gateway_redis.cache_nodes[0].address
}


output "kubernetes_provider_info_cluster" {
  description = "Info to use with kubernetes providers"
  value = {
    config_path            = "kubeconfig_${var.env_name}-eks-cluster-new"
    config_context         = var.env_name
    host                   = data.aws_eks_cluster.cluster_new.endpoint
    cluster_ca_certificate = base64decode(data.aws_eks_cluster.cluster_new.certificate_authority.0.data)
    token                  = data.aws_eks_cluster_auth.cluster_new.token
  }

}

output "redis_cache_address" {
  description = "Output of the redis_cache node address"
  value       = aws_elasticache_cluster.backend-redis.cache_nodes[0].address
}

output "redis_cache_port" {
  description = "Output of the redis_cache node port"
  value       = aws_elasticache_cluster.backend-redis.cache_nodes[0].port
}

output "matomo" {
  value = {
    persistent-volume-id       = try(module.matomo[0].matomo-persistent-volume_id, {})
    matomo-efs-id              = try(module.matomo[0].matomo-efs-id, {})
    matomo-efs-access-point-id = try(module.matomo[0].matomo-efs-access-point-id, {})
    matomo-database-details    = try(module.matomo[0].database-details, {})
    metabase-database-details  = try(module.matomo[0].metabase-database-details, {})
    airbyte-database-details   = try(module.matomo[0].airbyte-database-details, {})
  }
}
output "eks_role_name" { value = module.eks_cluster.cluster_iam_role_arn }

output "nodebb-data" {
  sensitive = true
  value = {
    nodebb_availability_zone = local.nodebb_availability_zone
    nodebb_efs_id            = aws_efs_file_system.nodebb-uploads.id
    nodebb_access_point_id   = aws_efs_access_point.efs-access-point-nodebb.id
    nodebb_redis_host        = aws_elasticache_cluster.nodebb-redis.cache_nodes[0].address
  }
}

output "transcription-s3-bucket-name" {
  value = aws_s3_bucket.transcription_s3_bucket.id
}

output "transcription-s3-bucket-region" {
  value = aws_s3_bucket.transcription_s3_bucket.region
}

output "registered-region-cidr-map" {
  value = local.registered_cidrs
}
