output "cluster_name" { value = module.staging.cluster_name }
output "aws_region" { value = module.staging.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.staging.postgres_configs
}
output "elasticsearch_hostnames" { value = module.staging.elasticsearch_hostnames }
output "route53_zone_name" { value = module.staging.route53_zone_name }
output "route53_name_servers" { value = module.staging.route53_name_servers }
output "api_gateway_redis_host" { value = module.staging.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.staging.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.staging.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.staging.image-api-s3-bucket-name }
