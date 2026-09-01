locals {
  frontend_base_domain = var.env_name == "prod" ? "ndla.no" : "${var.env_name}.ndla.no"
  frontend_aliases = [
    local.frontend_base_domain,
    "www.${local.frontend_base_domain}",
    "stier.${local.frontend_base_domain}"
  ]
  // ***REMOVED***
  registered_cidrs = {
    "Oslo" = {
      restrict = false
      cidrs = [
        "***REMOVED***/32",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***",
        "***REMOVED***"
      ]
    }
    "Akershus" = {
      cidrs = ["***REMOVED***"]
    },
    "Vestland" = {
      cidrs = [
        "***REMOVED***",
        "***REMOVED***"
      ]
    }
  }

  frontend_blocked_cidrs = flatten([
    for _, region in local.registered_cidrs : region.cidrs
    if lookup(region, "restrict", false)
  ])

  frontend_origin_id = "${var.env_name}-frontend"

  frontend_alias_target = {
    name                   = aws_cloudfront_distribution.frontend[0].domain_name
    zone_id                = aws_cloudfront_distribution.frontend[0].hosted_zone_id
    evaluate_target_health = false
  }
}

resource "aws_acm_certificate" "frontend" {
  provider                  = aws.virginia
  count                     = 1
  domain_name               = local.frontend_base_domain
  subject_alternative_names = [for alias in local.frontend_aliases : alias if alias != local.frontend_base_domain]
  validation_method         = "DNS"
}

resource "aws_route53_record" "frontend_certificate_validation" {
  provider = aws.virginia
  for_each = {
    for dvo in aws_acm_certificate.frontend[0].domain_validation_options : dvo.domain_name => {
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
  zone_id         = aws_route53_zone.env-ndla-no[0].zone_id
}

resource "aws_acm_certificate_validation" "frontend" {
  provider        = aws.virginia
  count           = 1
  certificate_arn = aws_acm_certificate.frontend[0].arn
  validation_record_fqdns = [
    for record in aws_route53_record.frontend_certificate_validation : record.fqdn
  ]
}

resource "aws_cloudfront_origin_request_policy" "frontend" {
  count = 1

  name    = "${var.env_name}-frontend-origin-request"
  comment = "Forward all headers, cookies, and query strings."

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

resource "aws_cloudfront_function" "frontend_restricted" {
  provider = aws.virginia
  count    = 1

  name    = "${var.env_name}-frontend-restricted"
  runtime = "cloudfront-js-2.0"
  comment = "Evaluates blocked CIDRs before cache evaluation."
  publish = true

  code = templatefile("${path.module}/restricted-cidr-handling.js.tpl", {
    restrictedCidrs = jsonencode(local.frontend_blocked_cidrs)
  })
}

resource "aws_cloudfront_cache_policy" "frontend" {
  count = 1

  name    = "${var.env_name}-frontend-cache"
  comment = "Cache frontend responses while keeping host, session cookies, and query strings in the key."

  default_ttl = 0
  max_ttl     = 86400
  min_ttl     = 0

  parameters_in_cache_key_and_forwarded_to_origin {
    enable_accept_encoding_gzip   = true
    enable_accept_encoding_brotli = true

    cookies_config {
      cookie_behavior = "whitelist"
      cookies {
        items = ["ndla_session_expires_at_v2", "feide_id_token"]
      }
    }

    headers_config {
      header_behavior = "whitelist"
      headers {
        items = ["Host"]
      }
    }

    query_strings_config {
      query_string_behavior = "all"
    }
  }
}

resource "aws_cloudfront_distribution" "frontend" {
  count = 1

  enabled             = true
  aliases             = local.frontend_aliases
  price_class         = "PriceClass_100"
  default_root_object = ""

  origin {
    domain_name = var.ingress_domain_name
    origin_id   = local.frontend_origin_id

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    allowed_methods  = ["GET", "HEAD", "OPTIONS"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = local.frontend_origin_id

    cache_policy_id          = aws_cloudfront_cache_policy.frontend[0].id
    origin_request_policy_id = aws_cloudfront_origin_request_policy.frontend[0].id
    viewer_protocol_policy   = "redirect-to-https"
    compress                 = true

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.frontend_restricted[0].arn
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate.frontend[0].arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }

  depends_on = [aws_acm_certificate_validation.frontend]
}

resource "aws_cloudwatch_log_group" "frontend_access_logs" {
  provider = aws.virginia

  name              = "/aws/vendedlogs/cloudfront/${var.env_name}-frontend"
  retention_in_days = local.cloudfront_access_log_retention_in_days
}

resource "aws_cloudwatch_log_delivery_source" "frontend_access_logs" {
  provider = aws.virginia

  name         = "${var.env_name}-frontend-access-logs"
  log_type     = "ACCESS_LOGS"
  resource_arn = aws_cloudfront_distribution.frontend[0].arn
}

resource "aws_cloudwatch_log_delivery_destination" "frontend_access_logs" {
  provider = aws.virginia

  name          = "${var.env_name}-frontend-access-logs"
  output_format = "json"

  delivery_destination_configuration {
    destination_resource_arn = aws_cloudwatch_log_group.frontend_access_logs.arn
  }
}

resource "aws_cloudwatch_log_delivery" "frontend_access_logs" {
  provider = aws.virginia

  delivery_source_name     = aws_cloudwatch_log_delivery_source.frontend_access_logs.name
  delivery_destination_arn = aws_cloudwatch_log_delivery_destination.frontend_access_logs.arn
  record_fields            = local.cloudfront_access_log_fields

  depends_on = [aws_cloudwatch_log_resource_policy.cloudfront_vended_logs]
}
