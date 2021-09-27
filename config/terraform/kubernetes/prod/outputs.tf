output "cluster_name" { value = module.prod.cluster_name }
output "aws_region" { value = module.prod.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.prod.postgres_configs
}
output "elasticsearch_hostnames" { value = module.prod.elasticsearch_hostnames }
output "route53_zone_name" { value = module.prod.route53_zone_name }
output "route53_name_servers" { value = module.prod.route53_name_servers }
output "api_gateway_redis_host" { value = module.prod.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.prod.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.prod.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.prod.image-api-s3-bucket-name }
