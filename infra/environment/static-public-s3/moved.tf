// TODO: Remove when resources has been moved in all environments

moved {
  from = aws_acm_certificate.cloudfront_cert
  to   = module.cloudfront.aws_acm_certificate.cloudfront_cert
}

moved {
  from = aws_route53_record.cloudfront_cert_validation
  to   = module.cloudfront.aws_route53_record.cloudfront_cert_validation
}

moved {
  from = aws_acm_certificate_validation.cloudfront_cert_validation
  to   = module.cloudfront.aws_acm_certificate_validation.cloudfront_cert_validation
}

moved {
  from = aws_cloudfront_distribution.s3_cloudfront
  to   = module.cloudfront.aws_cloudfront_distribution.s3_cloudfront
}
