locals {
  api_domain    = "api.${local.dns_root_domain}"
  api_origin_id = "${var.env_name}-api"
}

resource "aws_acm_certificate" "api" {
  provider          = aws.virginia
  count             = local.create_dns_records ? 1 : 0
  domain_name       = local.api_domain
  validation_method = "DNS"
}

resource "aws_route53_record" "api_certificate_validation" {
  provider = aws.virginia
  for_each = local.create_dns_records ? {
    for dvo in aws_acm_certificate.api[0].domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  } : {}

  allow_overwrite = true
  name            = each.value.name
  records         = [each.value.record]
  ttl             = 60
  type            = each.value.type
  zone_id         = aws_route53_zone.env-ndla-no[0].zone_id
}

resource "aws_acm_certificate_validation" "api" {
  provider        = aws.virginia
  count           = local.create_dns_records ? 1 : 0
  certificate_arn = aws_acm_certificate.api[0].arn
  validation_record_fqdns = [
    for record in aws_route53_record.api_certificate_validation : record.fqdn
  ]
}

resource "aws_wafv2_web_acl" "api" {
  provider = aws.virginia
  count    = local.create_dns_records ? 1 : 0

  name  = "${var.env_name}-api"
  scope = "CLOUDFRONT"

  default_action {
    allow {}
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "${var.env_name}-api"
    sampled_requests_enabled   = true
  }

  // Must ignore when using separate rule resources
  lifecycle {
    ignore_changes = [rule]
  }
}

// Allow all traffic from our own VPC NAT Gateway
resource "aws_wafv2_ip_set" "api_trusted" {
  provider           = aws.virginia
  count              = local.create_dns_records ? 1 : 0
  name               = "${var.env_name}-api-trusted"
  scope              = "CLOUDFRONT"
  ip_address_version = "IPV4"
  addresses          = [for ip in module.vpc.nat_public_ips : "${ip}/32"]
}

resource "aws_wafv2_web_acl_rule" "api_trusted_allow" {
  provider    = aws.virginia
  count       = local.create_dns_records ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.api[0].arn

  name     = "AllowVpcNatGatewayTraffic"
  priority = 0

  action {
    allow {}
  }

  statement {
    ip_set_reference_statement {
      arn = aws_wafv2_ip_set.api_trusted[0].arn
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AllowVpcNatGatewayTraffic"
    sampled_requests_enabled   = true
  }
}

data "onepassword_item" "upptime_bot_token" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "upptime-bot-token"
}

resource "aws_wafv2_web_acl_rule" "api_upptime_bot_allow" {
  provider    = aws.virginia
  count       = local.create_dns_records ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.api[0].arn

  name     = "AllowNdlaUpptimeBot"
  priority = 1

  action {
    allow {}
  }

  statement {
    byte_match_statement {
      field_to_match {
        single_header {
          name = "ndla-upptime-bot"
        }
      }
      positional_constraint = "EXACTLY"
      search_string         = data.onepassword_item.upptime_bot_token.credential

      text_transformation {
        priority = 0
        type     = "NONE"
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AllowNdlaUpptimeBot"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "api_rate_limit" {
  provider    = aws.virginia
  count       = local.create_dns_records ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.api[0].arn

  name     = "AWS-RateBasedRule-IP"
  priority = 2

  action {
    count {}
  }

  statement {
    rate_based_statement {
      limit              = 5000
      aggregate_key_type = "IP"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "RateBasedRule-IP"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "api_ip_reputation" {
  provider    = aws.virginia
  count       = local.create_dns_records ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.api[0].arn

  name     = "AWS-AWSManagedRulesAmazonIpReputationList"
  priority = 3

  override_action {
    none {}
  }

  statement {
    managed_rule_group_statement {
      name        = "AWSManagedRulesAmazonIpReputationList"
      vendor_name = "AWS"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AmazonIpReputationList"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "api_known_bad_inputs" {
  provider    = aws.virginia
  count       = local.create_dns_records ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.api[0].arn

  name     = "AWS-AWSManagedRulesKnownBadInputsRuleSet"
  priority = 4

  override_action {
    none {}
  }

  statement {
    managed_rule_group_statement {
      name        = "AWSManagedRulesKnownBadInputsRuleSet"
      vendor_name = "AWS"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "KnownBadInputs"
    sampled_requests_enabled   = true
  }
}

resource "aws_cloudfront_cache_policy" "api" {
  count = local.create_dns_records ? 1 : 0

  name    = "${var.env_name}-api-cache"
  comment = "Cache policy for the NDLA backend API."

  min_ttl     = 0
  default_ttl = 300      // 5 minutes
  max_ttl     = 31536000 // 1 year

  parameters_in_cache_key_and_forwarded_to_origin {
    enable_accept_encoding_brotli = true
    enable_accept_encoding_gzip   = true

    headers_config {
      header_behavior = "whitelist"
      headers {
        items = ["Authorization", "FeideAuthorization", "Ndla-Bypass-Cache", "VersionHash"]
      }
    }

    cookies_config {
      cookie_behavior = "none"
    }

    query_strings_config {
      query_string_behavior = "all"
    }
  }
}

resource "aws_cloudfront_origin_request_policy" "api" {
  count = local.create_dns_records ? 1 : 0

  name    = "${var.env_name}-api-origin-request"
  comment = "Forward all viewer headers, cookies, and query strings to the API origin."

  headers_config {
    header_behavior = "allViewer"
  }

  cookies_config {
    cookie_behavior = "all"
  }

  query_strings_config {
    query_string_behavior = "all"
  }
}

resource "aws_cloudfront_distribution" "api" {
  depends_on = [aws_acm_certificate_validation.api]
  count      = local.create_dns_records ? 1 : 0

  enabled         = true
  aliases         = [local.api_domain]
  price_class     = "PriceClass_100"
  web_acl_id      = aws_wafv2_web_acl.api[0].arn
  is_ipv6_enabled = true

  origin {
    domain_name = var.ingress_domain_name
    origin_id   = local.api_origin_id

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
      // Try to match Gateway's timeout and keepalive
      origin_read_timeout      = 120
      origin_keepalive_timeout = 10
    }
  }

  default_cache_behavior {
    allowed_methods  = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = local.api_origin_id

    cache_policy_id          = aws_cloudfront_cache_policy.api[0].id
    origin_request_policy_id = aws_cloudfront_origin_request_policy.api[0].id
    viewer_protocol_policy   = "redirect-to-https"
    compress                 = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate.api[0].arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }
}

resource "aws_cloudwatch_log_group" "api_access_logs" {
  provider = aws.virginia
  count    = local.create_dns_records ? 1 : 0

  name              = "/aws/vendedlogs/cloudfront/${var.env_name}-api"
  retention_in_days = local.cloudfront_access_log_retention_in_days
}

resource "aws_cloudwatch_log_delivery_source" "api_access_logs" {
  provider = aws.virginia
  count    = local.create_dns_records ? 1 : 0

  name         = "${var.env_name}-api-access-logs"
  log_type     = "ACCESS_LOGS"
  resource_arn = aws_cloudfront_distribution.api[0].arn
}

resource "aws_cloudwatch_log_delivery_destination" "api_access_logs" {
  provider = aws.virginia
  count    = local.create_dns_records ? 1 : 0

  name          = "${var.env_name}-api-access-logs"
  output_format = "json"

  delivery_destination_configuration {
    destination_resource_arn = aws_cloudwatch_log_group.api_access_logs[0].arn
  }
}

resource "aws_cloudwatch_log_delivery" "api_access_logs" {
  provider = aws.virginia
  count    = local.create_dns_records ? 1 : 0

  delivery_source_name     = aws_cloudwatch_log_delivery_source.api_access_logs[0].name
  delivery_destination_arn = aws_cloudwatch_log_delivery_destination.api_access_logs[0].arn
  record_fields            = local.cloudfront_access_log_fields

  depends_on = [aws_cloudwatch_log_resource_policy.cloudfront_vended_logs]
}

resource "aws_route53_record" "api" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = local.api_domain
  type    = "A"

  alias {
    name                   = aws_cloudfront_distribution.api[0].domain_name
    zone_id                = aws_cloudfront_distribution.api[0].hosted_zone_id
    evaluate_target_health = false
  }
}

moved {
  from = aws_route53_record.root_record_env
  to   = aws_route53_record.api
}

resource "aws_elasticache_subnet_group" "api-gateway-redis-subnet" {
  name       = "redis-subnet-${var.env_name}"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_cluster" "api_gateway_redis" {
  cluster_id           = "gw-redis-${var.env_name}"
  engine               = "redis"
  node_type            = "cache.t2.medium"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  engine_version       = "7.1"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.api-gateway-redis-subnet.name
  security_group_ids   = [aws_security_group.worker_group_sg.id]
}
