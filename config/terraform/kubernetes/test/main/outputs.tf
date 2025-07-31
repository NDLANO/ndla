output "cluster_name" { value = module.test.cluster_name }
output "aws_region" { value = module.test.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.test.postgres_configs
}
output "route53_zone_name" { value = module.test.route53_zone_name }
output "route53_env_zone_id" { value = module.test.route53_env_zone_id }
output "route53_name_servers" { value = module.test.route53_name_servers }
output "api_gateway_redis_host" { value = module.test.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.test.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.test.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.test.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.test.redis_cache_port }
output "redis_cache_address" { value = module.test.redis_cache_address }
output "matomo" {
  sensitive = true
  value     = module.test.matomo
}
output "kubernetes_provider_info_cluster" {
  sensitive = true
  value     = module.test.kubernetes_provider_info_cluster
}
output "eks_role_name" { value = module.test.eks_role_name }
output "bookstack-data" {
  sensitive = true
  value     = module.test.bookstack-data
}

output "nodebb-data" {
  sensitive = true
  value     = module.test.nodebb-data
}
output "nodebb-url" {
  value = module.test.nodebb-url
}
output "grafana-user" {
  sensitive = true
  value     = module.test.grafana-user
}
output "grafana_volume" {
  value = {
    id   = module.test.grafana_volume_id
    zone = module.test.grafana_volume_availability_zone
  }
}
output "bedrock-user" {
  sensitive = true
  value     = module.test.bedrock-user
}
output "bedrock-model" {
  value = module.test.bedrock-model
}
output "prometheus_volume" {
  value = {
    id   = module.test.prometheus_volume_id
    zone = module.test.prometheus_volume_availability_zone
  }
}
output "airbyte-s3-bucket-name" {
  value = module.test.airbyte-s3-bucket-name
}
output "transcription-s3-bucket-name" {
  value = module.test.transcription-s3-bucket-name
}
output "transcription-s3-bucket-region" {
  value = module.test.transcription-s3-bucket-region
}
