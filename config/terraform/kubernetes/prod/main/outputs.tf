output "cluster_name" { value = module.prod.cluster_name }
output "aws_region" { value = module.prod.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.prod.postgres_configs
}
output "route53_zone_name" { value = module.prod.route53_zone_name }
output "route53_env_zone_id" { value = aws_route53_zone.ndla-no.zone_id }
output "route53_name_servers" { value = module.prod.route53_name_servers }
output "api_gateway_redis_host" { value = module.prod.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.prod.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.prod.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.prod.image-api-s3-bucket-name }
output "redis_cache_port" { value = module.prod.redis_cache_port }
output "redis_cache_address" { value = module.prod.redis_cache_address }
output "matomo" {
  sensitive = true
  value     = module.prod.matomo
}

output "kubernetes_provider_info_cluster" {
  sensitive = true
  value     = module.prod.kubernetes_provider_info_cluster
}
output "eks_role_name" { value = module.prod.eks_role_name }
output "bookstack-data" {
  sensitive = true
  value     = module.prod.bookstack-data
}
output "nodebb-data" {
  sensitive = true
  value     = module.prod.nodebb-data
}
output "nodebb-url" {
  value = module.prod.nodebb-url
}
output "grafana-user" {
  sensitive = true
  value     = module.prod.grafana-user
}
output "grafana_volume" {
  value = {
    id   = module.prod.grafana_volume_id
    zone = module.prod.grafana_volume_availability_zone
  }
}
output "bedrock-user" {
  sensitive = true
  value     = module.prod.bedrock-user
}
output "bedrock-model" {
  value = module.prod.bedrock-model
}
output "prometheus_volume" {
  value = {
    id   = module.prod.prometheus_volume_id
    zone = module.prod.prometheus_volume_availability_zone
  }
}
output "airbyte-s3-bucket-name" {
  value = module.prod.airbyte-s3-bucket-name
}
output "transcription-s3-bucket-name" {
  value = module.prod.transcription-s3-bucket-name
}
output "transcription-s3-bucket-region" {
  value = module.prod.transcription-s3-bucket-region
}
