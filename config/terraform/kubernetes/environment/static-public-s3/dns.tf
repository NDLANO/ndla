resource "aws_route53_record" "static-host" {
  zone_id = var.zone_id

  name = "statisk"
  type = "A"

  alias {
    evaluate_target_health = false
    name                   = aws_cloudfront_distribution.s3_cloudfront.domain_name
    zone_id                = aws_cloudfront_distribution.s3_cloudfront.hosted_zone_id
  }
}
