resource "aws_route53_record" "static-transfer-host" {
  count   = var.create_dns_records && var.env_name != "prod" ? 1 : 0 # TODO: Prod record
  zone_id = var.zone_id

  name    = "static-ftp"
  type    = "CNAME"
  ttl     = 3600
  records = [aws_transfer_server.static-transfer-server.endpoint]
}

resource "aws_route53_record" "static-host" {
  count   = var.create_dns_records && var.env_name != "prod" ? 1 : 0 # TODO: Prod record
  zone_id = var.zone_id

  name = "statisk"
  type = "A"

  alias {
    evaluate_target_health = false
    name                   = aws_cloudfront_distribution.s3_cloudfront.domain_name
    zone_id                = aws_cloudfront_distribution.s3_cloudfront.hosted_zone_id
  }
}

output "cloudfront_domain_name" {
  value = aws_cloudfront_distribution.s3_cloudfront.domain_name
}

output "cloudfront_hosted_zone_id" {
  value = aws_cloudfront_distribution.s3_cloudfront.hosted_zone_id
}