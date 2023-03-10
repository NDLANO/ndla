output "cluster_name" { value = module.staging.cluster_name }
output "aws_region" { value = module.staging.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.staging.postgres_configs
}
#output "elasticsearch_hostnames" { value = module.staging.elasticsearch_hostnames }
output "route53_zone_name" { value = module.staging.route53_zone_name }
output "route53_name_servers" { value = module.staging.route53_name_servers }
output "api_gateway_redis_host" { value = module.staging.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.staging.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.staging.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.staging.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.staging.redis_cache_port }
output "redis_cache_address" { value = module.staging.redis_cache_address }
output "matomo-persistent-volume_id" { value = module.staging.matomo-persistent-volume_id}

output "database-details" {
  sensitive = true
  value = module.staging.database-details
}
output "kubernetes_provider_info" { 
  sensitive = true
  value = module.staging.kubernetes_provider_info
}

output "kubernetes_provider_info_cluster" { 
  sensitive = true
  value = module.staging.kubernetes_provider_info_cluster
}

output "kubernetes_provider_info_host" {
  value = module.staging.kubernetes_provider_info.host
}
output "kubernetes_provider_info_cluster_ca_certificate" {
  value = module.staging.kubernetes_provider_info.cluster_ca_certificate
}
output "eks_role_name" { value = module.staging.eks_role_name}
