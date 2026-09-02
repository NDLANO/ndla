// TODO: Remove after the resources has been moved in all environments

moved {
  from = aws_acm_certificate.api[0]
  to   = module.api_cloudfront[0].aws_acm_certificate.cloudfront_cert
}

moved {
  from = aws_route53_record.api_certificate_validation
  to   = module.api_cloudfront[0].aws_route53_record.cloudfront_cert_validation
}

moved {
  from = aws_acm_certificate_validation.api[0]
  to   = module.api_cloudfront[0].aws_acm_certificate_validation.cloudfront_cert_validation
}

moved {
  from = aws_cloudfront_cache_policy.api[0]
  to   = module.api_cloudfront[0].aws_cloudfront_cache_policy.this
}

moved {
  from = aws_cloudfront_origin_request_policy.api[0]
  to   = module.api_cloudfront[0].aws_cloudfront_origin_request_policy.this
}

moved {
  from = aws_cloudfront_distribution.api[0]
  to   = module.api_cloudfront[0].aws_cloudfront_distribution.s3_cloudfront
}

moved {
  from = aws_wafv2_web_acl.api[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl.this[0]
}

moved {
  from = aws_wafv2_ip_set.api_trusted[0]
  to   = module.api_cloudfront[0].aws_wafv2_ip_set.trusted[0]
}

moved {
  from = aws_wafv2_web_acl_rule.api_trusted_allow[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl_rule.trusted_allow[0]
}

moved {
  from = aws_wafv2_web_acl_rule.api_upptime_bot_allow[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl_rule.upptime_bot_allow[0]
}

moved {
  from = aws_wafv2_web_acl_rule.api_rate_limit[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl_rule.rate_limit[0]
}

moved {
  from = aws_wafv2_web_acl_rule.api_ip_reputation[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl_rule.ip_reputation[0]
}

moved {
  from = aws_wafv2_web_acl_rule.api_known_bad_inputs[0]
  to   = module.api_cloudfront[0].aws_wafv2_web_acl_rule.known_bad_inputs[0]
}

moved {
  from = aws_cloudwatch_log_group.api_access_logs[0]
  to   = module.api_cloudfront[0].aws_cloudwatch_log_group.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery_source.api_access_logs[0]
  to   = module.api_cloudfront[0].aws_cloudwatch_log_delivery_source.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery_destination.api_access_logs[0]
  to   = module.api_cloudfront[0].aws_cloudwatch_log_delivery_destination.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery.api_access_logs[0]
  to   = module.api_cloudfront[0].aws_cloudwatch_log_delivery.access_logs[0]
}

moved {
  from = aws_acm_certificate.frontend[0]
  to   = module.frontend_cloudfront.aws_acm_certificate.cloudfront_cert
}

moved {
  from = aws_route53_record.frontend_certificate_validation
  to   = module.frontend_cloudfront.aws_route53_record.cloudfront_cert_validation
}

moved {
  from = aws_acm_certificate_validation.frontend[0]
  to   = module.frontend_cloudfront.aws_acm_certificate_validation.cloudfront_cert_validation
}

moved {
  from = aws_cloudfront_cache_policy.frontend[0]
  to   = module.frontend_cloudfront.aws_cloudfront_cache_policy.this
}

moved {
  from = aws_cloudfront_origin_request_policy.frontend[0]
  to   = module.frontend_cloudfront.aws_cloudfront_origin_request_policy.this
}

moved {
  from = aws_cloudfront_distribution.frontend[0]
  to   = module.frontend_cloudfront.aws_cloudfront_distribution.s3_cloudfront
}

moved {
  from = aws_cloudwatch_log_group.frontend_access_logs
  to   = module.frontend_cloudfront.aws_cloudwatch_log_group.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery_source.frontend_access_logs
  to   = module.frontend_cloudfront.aws_cloudwatch_log_delivery_source.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery_destination.frontend_access_logs
  to   = module.frontend_cloudfront.aws_cloudwatch_log_delivery_destination.access_logs[0]
}

moved {
  from = aws_cloudwatch_log_delivery.frontend_access_logs
  to   = module.frontend_cloudfront.aws_cloudwatch_log_delivery.access_logs[0]
}
