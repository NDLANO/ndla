locals {
  name                  = coalesce(var.name, replace(var.domain_name, ".", "-"))
  name_prefix           = "${var.env_name}-${local.name}"
  origin_id             = var.domain_name
  is_s3_origin          = var.origin_type == "s3"
  query_string_behavior = var.forward_query_string ? "all" : "none"
  // S3 website endpoints only speak HTTP
  origin_protocol_policy = var.origin_type == "s3_website" ? "http-only" : var.origin_protocol_policy
  cache_key_headers      = coalesce(var.cache_key_headers, var.forward_host ? ["Host"] : ["Origin"])
  aliases                = concat([var.domain_name], var.additional_domain_names)

  viewer_request_function_arn = var.normalize_double_slashes ? aws_cloudfront_function.normalize_url[0].arn : var.viewer_request_function_arn
}

resource "aws_cloudfront_cache_policy" "this" {
  name    = "${local.name_prefix}-cache"
  comment = "Cache policy for ${var.domain_name}."

  min_ttl     = var.min_ttl
  default_ttl = var.default_ttl
  max_ttl     = var.max_ttl

  parameters_in_cache_key_and_forwarded_to_origin {
    enable_accept_encoding_brotli = true
    enable_accept_encoding_gzip   = true

    headers_config {
      header_behavior = length(local.cache_key_headers) > 0 ? "whitelist" : "none"

      dynamic "headers" {
        for_each = length(local.cache_key_headers) > 0 ? [1] : []

        content {
          items = local.cache_key_headers
        }
      }
    }

    cookies_config {
      cookie_behavior = length(var.cache_key_cookies) > 0 ? "whitelist" : "none"

      dynamic "cookies" {
        for_each = length(var.cache_key_cookies) > 0 ? [1] : []

        content {
          items = var.cache_key_cookies
        }
      }
    }

    query_strings_config {
      query_string_behavior = local.query_string_behavior
    }
  }
}

resource "aws_cloudfront_origin_request_policy" "this" {
  name    = "${local.name_prefix}-origin-request"
  comment = "Origin request policy for ${var.domain_name}."

  headers_config {
    header_behavior = var.forward_host ? "allViewer" : "allExcept"

    dynamic "headers" {
      for_each = var.forward_host ? [] : [1]

      content {
        items = ["Host"]
      }
    }
  }

  cookies_config {
    cookie_behavior = var.forward_cookies ? "all" : "none"
  }

  query_strings_config {
    query_string_behavior = local.query_string_behavior
  }
}

resource "aws_cloudfront_function" "normalize_url" {
  provider = aws.virginia
  count    = var.normalize_double_slashes ? 1 : 0

  name    = "${local.name}-normalize-url"
  runtime = "cloudfront-js-2.0"
  comment = "Rewrite consecutive slashes to a single slash."
  publish = true

  code = <<-EOT
    function handler(event) {
        var request = event.request;
        request.uri = request.uri.replace(/\/+/g, '/');
        return request;
    }
  EOT
}

resource "aws_cloudfront_origin_access_control" "s3" {
  count = local.is_s3_origin ? 1 : 0

  name                              = var.domain_name
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

resource "aws_cloudfront_distribution" "this" {
  enabled         = true
  aliases         = local.aliases
  price_class     = var.price_class
  is_ipv6_enabled = var.is_ipv6_enabled
  web_acl_id      = var.enable_waf ? aws_wafv2_web_acl.this[0].arn : null

  origin {
    domain_name              = var.origin_domain_name
    origin_id                = local.origin_id
    origin_path              = var.origin_path
    origin_access_control_id = local.is_s3_origin ? aws_cloudfront_origin_access_control.s3[0].id : null

    dynamic "custom_origin_config" {
      for_each = local.is_s3_origin ? [] : [1]

      content {
        http_port                = 80
        https_port               = 443
        origin_protocol_policy   = local.origin_protocol_policy
        origin_ssl_protocols     = ["TLSv1.2"]
        origin_read_timeout      = var.origin_read_timeout
        origin_keepalive_timeout = var.origin_keepalive_timeout
      }
    }
  }

  default_cache_behavior {
    allowed_methods        = var.allowed_methods
    cached_methods         = var.cached_methods
    target_origin_id       = local.origin_id
    viewer_protocol_policy = "redirect-to-https"

    cache_policy_id          = aws_cloudfront_cache_policy.this.id
    origin_request_policy_id = aws_cloudfront_origin_request_policy.this.id

    compress = true

    dynamic "function_association" {
      for_each = local.viewer_request_function_arn != null ? [1] : []

      content {
        event_type   = "viewer-request"
        function_arn = local.viewer_request_function_arn
      }
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate.cloudfront_cert.arn
    minimum_protocol_version = "TLSv1.2_2021"
    ssl_support_method       = "sni-only"
  }

  depends_on = [aws_acm_certificate_validation.cloudfront_cert_validation]
}

resource "aws_cloudfront_monitoring_subscription" "this" {
  count           = var.enable_additional_metrics ? 1 : 0
  distribution_id = aws_cloudfront_distribution.this.id

  monitoring_subscription {
    realtime_metrics_subscription_config {
      realtime_metrics_subscription_status = "Enabled"
    }
  }
}
