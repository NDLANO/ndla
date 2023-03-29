output "cluster_name" { value = module.prod.cluster_name }
output "aws_region" { value = module.prod.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.prod.postgres_configs
}
#output "elasticsearch_hostnames" { value = module.prod.elasticsearch_hostnames }
output "route53_zone_name" { value = module.prod.route53_zone_name }
output "route53_name_servers" { value = module.prod.route53_name_servers }
output "api_gateway_redis_host" { value = module.prod.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.prod.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.prod.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.prod.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.prod.redis_cache_port }
output "redis_cache_address" { value = module.prod.redis_cache_address }
output "matomo-persistent-volume_id" { value = module.prod.matomo-persistent-volume_id}

output "database-details" {
  sensitive = true
  value = module.prod.database-details
}
output "kubernetes_provider_info" { 
  sensitive = true
  value = module.prod.kubernetes_provider_info
}

output "kubernetes_provider_info_cluster" { 
  sensitive = true
  value = module.prod.kubernetes_provider_info_cluster
}