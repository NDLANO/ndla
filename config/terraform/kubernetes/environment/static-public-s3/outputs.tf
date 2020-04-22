output "cloudfront_domain_name" {
  value = aws_cloudfront_distribution.s3_cloudfront.domain_name
}

output "cloudfront_hosted_zone_id" {
  value = aws_cloudfront_distribution.s3_cloudfront.hosted_zone_id
}

output "transfer_server_endpoint" {
  value = aws_transfer_server.static-transfer-server.endpoint
}