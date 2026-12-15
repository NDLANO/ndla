resource "aws_route53_record" "static-host" {
  zone_id = var.zone_id

  name = "statisk"
  type = "A"

  alias {
    evaluate_target_health = false
    name                   = module.cloudfront.cloudfront_domain_name
    zone_id                = module.cloudfront.cloudfront_hosted_zone_id
  }
}
