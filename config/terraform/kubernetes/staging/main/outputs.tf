output "cluster_name" { value = module.staging.cluster_name }
output "aws_region" { value = module.staging.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.staging.postgres_configs
}
#output "elasticsearch_hostnames" { value = module.staging.elasticsearch_hostnames }
output "route53_zone_name" { value = module.staging.route53_zone_name }
output "route53_env_zone_id" { value = module.staging.route53_env_zone_id }
output "route53_name_servers" { value = module.staging.route53_name_servers }
output "api_gateway_redis_host" { value = module.staging.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.staging.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.staging.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.staging.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.staging.redis_cache_port }
output "redis_cache_address" { value = module.staging.redis_cache_address }
output "matomo" {
  sensitive = true
  value     = module.staging.matomo
}

output "kubernetes_provider_info_cluster" {
  sensitive = true
  value     = module.staging.kubernetes_provider_info_cluster
}

output "eks_role_name" { value = module.staging.eks_role_name }
output "bookstack-data" {
  sensitive = true
  value     = module.staging.bookstack-data
}
output "nodebb-data" {
  sensitive = true
  value     = module.staging.nodebb-data
}
output "nodebb-url" {
  value = module.staging.nodebb-url
}
output "grafana-user" {
  sensitive = true
  value     = module.staging.grafana-user
}
output "grafana_volume" {
  value = {
    id   = module.staging.grafana_volume_id
    zone = module.staging.grafana_volume_availability_zone
  }
}
output "bedrock-user" {
  sensitive = true
  value     = module.staging.bedrock-user
}
output "bedrock-model" {
  value = module.staging.bedrock-model
}
output "prometheus_volume" {
  value = {
    id   = module.staging.prometheus_volume_id
    zone = module.staging.prometheus_volume_availability_zone
  }
}
output "airbyte-s3-bucket-name" {
  value = module.staging.airbyte-s3-bucket-name
}
output "transcription-s3-bucket-name" {
  value = module.staging.transcription-s3-bucket-name
}
output "transcription-s3-bucket-region" {
  value = module.staging.transcription-s3-bucket-region
}
