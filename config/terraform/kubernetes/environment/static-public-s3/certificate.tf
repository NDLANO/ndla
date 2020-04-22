// us-east-1 provider needed to create certificates since CloudFront requires certs to be located in this region
provider "aws" {
  alias  = "virginia"
  region = "us-east-1"
}

resource "aws_acm_certificate" "cloudfront_cert" {
  provider          = aws.virginia
  domain_name       = local.domain_name
  validation_method = "DNS"
}
resource "aws_route53_record" "cloudfront_cert_validation" {
  provider = aws.virginia
  name     = aws_acm_certificate.cloudfront_cert.domain_validation_options[0].resource_record_name
  type     = aws_acm_certificate.cloudfront_cert.domain_validation_options[0].resource_record_type
  zone_id  = var.zone_id
  records  = [aws_acm_certificate.cloudfront_cert.domain_validation_options[0].resource_record_value]
  ttl      = 60
}
resource "aws_acm_certificate_validation" "cloudfront_cert_validation" {
  provider        = aws.virginia
  certificate_arn = aws_acm_certificate.cloudfront_cert.arn
}