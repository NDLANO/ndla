resource "aws_acm_certificate" "cloudfront_cert" {
  provider                  = aws.virginia
  domain_name               = var.domain_name
  subject_alternative_names = length(var.additional_domain_names) > 0 ? var.additional_domain_names : null
  validation_method         = "DNS"
  key_algorithm             = "EC_secp384r1"

  lifecycle {
    create_before_destroy = true
  }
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

  depends_on = [aws_route53_record.cloudfront_cert_validation]
}
