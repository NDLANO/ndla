output "cloudfront_domain_name" {
  value = aws_cloudfront_distribution.s3_cloudfront.domain_name
}

output "cloudfront_distribution_id" {
  value = aws_cloudfront_distribution.s3_cloudfront.id
}

output "cloudfront_distribution_arn" {
  value = aws_cloudfront_distribution.s3_cloudfront.arn
}

output "cloudfront_hosted_zone_id" {
  value = aws_cloudfront_distribution.s3_cloudfront.hosted_zone_id
}

output "oac_id" {
  value = one(aws_cloudfront_origin_access_control.s3[*].id)
}
