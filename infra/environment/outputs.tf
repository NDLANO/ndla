output "aws_region" {
  value = local.aws_region
}

output "route53_zone_id" {
  value = try(aws_route53_zone.env-ndla-no[0].zone_id, null)
}

output "ingress_domain_name" {
  value = local.ingress_domain_name
}

output "elb_route53_zone_ids" {
  description = "A map of elb route53 zone ids based on aws region"
  value       = local.elb_route_53_zone_ids
}

output "frontend_cloudfront" {
  description = "CloudFront distribution details for the public frontend"
  value = {
    domain_name    = module.frontend_cloudfront.cloudfront_domain_name
    hosted_zone_id = module.frontend_cloudfront.cloudfront_hosted_zone_id
  }
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = local.cluster_name
}

output "vpc_id" {
  value = module.vpc.vpc_id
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
    "edlib-hub"        = try(module.edlib-hub-postgres[0].database-details, null)
  }
}

output "kubernetes_provider_info_cluster" {
  description = "Info to use with kubernetes providers"
  sensitive   = true
  value = {
    config_path            = "kubeconfig_${var.env_name}-eks-cluster-new"
    config_context         = var.env_name
    host                   = data.aws_eks_cluster.cluster_new.endpoint
    cluster_ca_certificate = base64decode(data.aws_eks_cluster.cluster_new.certificate_authority.0.data)
    token                  = data.aws_eks_cluster_auth.cluster_new.token
  }

}

output "valkey_cache_address" {
  description = "Output of the backend valkey_cache node address"
  value       = aws_elasticache_replication_group.backend_valkey.primary_endpoint_address
}

output "valkey_cache_port" {
  description = "Output of the backend valkey_cache node port"
  value       = aws_elasticache_replication_group.backend_valkey.port
}

output "matomo" {
  sensitive = true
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
    nodebb_redis_host        = aws_elasticache_replication_group.nodebb_valkey.primary_endpoint_address
    nodebb_redis_port        = aws_elasticache_replication_group.nodebb_valkey.port
  }
}

output "edlib-data" {
  description = "Connection details and bucket names for the Edlib applications"
  sensitive   = true
  value = {
    hub = {
      s3_bucket_name = try(module.edlib-hub-s3[0].bucket-name, null)
      s3_bucket_arn  = try(module.edlib-hub-s3[0].bucket_arn, null)
      s3_bucket_url  = try(module.edlib-hub-s3[0].bucket_domain_name, null)
    }
    contentauthor = {
      database       = try(module.edlib-contentauthor-mariadb[0].database-details, null)
      s3_bucket_name = try(module.edlib-contentauthor-s3[0].bucket-name, null)
      s3_bucket_arn  = try(module.edlib-contentauthor-s3[0].bucket_arn, null)
      s3_bucket_url  = try(module.edlib_contentauthor_cloudfront[0].cloudfront_domain_name, null)
    }
    valkey = {
      host = try(aws_elasticache_replication_group.edlib_valkey[0].primary_endpoint_address, null)
      port = try(aws_elasticache_replication_group.edlib_valkey[0].port, null)
    }
    meilisearch = {
      availability_zone = local.edlib_meilisearch_availability_zone
      volume_id         = try(aws_ebs_volume.edlib_meilisearch[0].id, null)
      master_key        = try(aws_secretsmanager_secret_version.edlib_meilisearch_master_key[0].secret_string, null)
    }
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

output "image_api_cloudfront_domain" {
  value = aws_route53_record.images_ndla_no_A.fqdn
}

output "image_api_cloudfront_distribution_id" {
  value = module.image_api_cloudfront.cloudfront_distribution_id
}

output "nat_public_ips" {
  value = module.vpc.nat_public_ips
}

output "api_cloudfront_access_log_group_name" {
  value = try(module.api_cloudfront[0].access_log_group_name, null)
}
