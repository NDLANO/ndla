output "cluster_name" { value = module.test.cluster_name }
output "aws_region" { value = module.test.aws_region }
output "postgres_configs" {
  sensitive = true
  value     = module.test.postgres_configs
}
output "elasticsearch_hostnames" { value = module.test.elasticsearch_hostnames }
output "route53_zone_name" { value = module.test.route53_zone_name }
output "route53_name_servers" { value = module.test.route53_name_servers }
output "api_gateway_redis_host" { value = module.test.api_gateway_redis_host }
output "article-api-attachments-s3-bucket-name" { value = module.test.article-api-attachments-s3-bucket-name }
output "audio-api-s3-bucket-name" { value = module.test.audio-api-s3-bucket-name }
output "image-api-s3-bucket-name" { value = module.test.image-api-s3-bucket-name }
