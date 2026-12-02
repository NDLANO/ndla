output "cloudfront_domain_name" {
  value = aws_cloudfront_distribution.this.domain_name
}

output "cloudfront_distribution_id" {
  value = aws_cloudfront_distribution.this.id
}

output "cloudfront_distribution_arn" {
  value = aws_cloudfront_distribution.this.arn
}

output "cloudfront_hosted_zone_id" {
  value = aws_cloudfront_distribution.this.hosted_zone_id
}

output "oac_id" {
  value = one(aws_cloudfront_origin_access_control.s3[*].id)
}

output "certificate_arn" {
  value = aws_acm_certificate.cloudfront_cert.arn
}

output "waf_web_acl_arn" {
  value = one(aws_wafv2_web_acl.this[*].arn)
}

output "access_log_group_name" {
  value = one(aws_cloudwatch_log_group.access_logs[*].name)
}

output "access_log_group_arn" {
  value = one(aws_cloudwatch_log_group.access_logs[*].arn)
}
