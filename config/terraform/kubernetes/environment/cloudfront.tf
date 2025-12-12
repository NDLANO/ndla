locals {
  frontend_base_domain = var.env_name == "prod" ? "ndla.no" : "${var.env_name}.ndla.no"
  frontend_aliases = [
    local.frontend_base_domain,
    "www.${local.frontend_base_domain}",
    "stier.${local.frontend_base_domain}"
  ]

  registered_cidrs = {
    "oslo" = {
      restrict = true
      cidrs = [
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
    "akershus" = {
      cidrs = ["***REMOVED***"]
    },
    "vestland" = {
      cidrs = [
        "***REMOVED***",
        "***REMOVED***"
      ]
    }
    # TODO: This is for testing purposes only, remove when done
    "jonas" = {
      restrict = true
      cidrs    = ["***REMOVED***"]
    }
  }

  frontend_blocked_cidrs = flatten([
    for _, region in local.registered_cidrs : region.cidrs
    if lookup(region, "restrict", false)
  ])

  frontend_origin_id = "${var.env_name}-frontend"

  // TODO: Remove logic to point to ELB when all environments use CloudFront
  frontend_alias_target = true ? {
    name                   = aws_cloudfront_distribution.frontend[0].domain_name
    zone_id                = aws_cloudfront_distribution.frontend[0].hosted_zone_id
    evaluate_target_health = false
    } : {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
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
  zone_id         = local.env_ndla_no_zone_id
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
  comment = "Forward host, cookies, and query strings to Kong for frontend routing."

  headers_config {
    header_behavior = "whitelist"
    headers {
      items = ["Host"]
    }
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
  comment = "Cache frontend responses while keeping host, cookies, and query strings in the key."

  default_ttl = 0
  max_ttl     = 86400
  min_ttl     = 0

  parameters_in_cache_key_and_forwarded_to_origin {
    cookies_config {
      cookie_behavior = "all"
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
