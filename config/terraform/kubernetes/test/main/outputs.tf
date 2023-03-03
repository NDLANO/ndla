output "cluster_name" { value = module.test.cluster_name }
output "aws_region" { value = module.test.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.test.postgres_configs
}
output "route53_zone_name" { value = module.test.route53_zone_name }
output "route53_name_servers" { value = module.test.route53_name_servers }
output "api_gateway_redis_host" { value = module.test.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.test.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.test.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.test.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.test.redis_cache_port }
output "redis_cache_address" { value = module.test.redis_cache_address }
output "matomo-persistent-volume_id" { value = module.test.matomo-persistent-volume_id}
output "database-details" {
  sensitive = true
  value = module.test.database-details
}
/* output "kubernetes_provider_info" { 
  sensitive = true
  value = module.test.kubernetes_provider_info
} */

output "kubernetes_provider_info_cluster" { 
  sensitive = true
  value = module.test.kubernetes_provider_info_cluster
}

/* output "kubernetes_provider_info_host" {
  value = module.test.kubernetes_provider_info.host
}
output "kubernetes_provider_info_cluster_ca_certificate" {
  value = module.test.kubernetes_provider_info.cluster_ca_certificate
} */
output "eks_role_name" { value = module.test.eks_role_name}