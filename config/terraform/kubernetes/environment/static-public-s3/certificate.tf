// us-east-1 provider needed to create certificates since CloudFront requires certs to be located in this region
terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = ">= 6.17.0"
      configuration_aliases = [aws.virginia]
    }
  }
}

resource "aws_acm_certificate" "cloudfront_cert" {
  provider          = aws.virginia
  domain_name       = local.domain_name
  validation_method = "DNS"
}

resource "aws_route53_record" "cloudfront_cert_validation" {
  provider = aws.virginia
  for_each = {
    for dvo in aws_acm_certificate.cloudfront_cert.domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  }

  allow_overwrite = true
  name            = each.value.name
  records         = [each.value.record]
  ttl             = 60
  type            = each.value.type
  zone_id         = var.zone_id
}

resource "aws_acm_certificate_validation" "cloudfront_cert_validation" {
  provider        = aws.virginia
  certificate_arn = aws_acm_certificate.cloudfront_cert.arn
}
