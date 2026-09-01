
locals {
  s3_origin_id          = var.domain_name
  policy_name           = "${var.env_name}-${replace(var.domain_name, ".", "-")}"
  query_string_behavior = var.forward_query_string ? "all" : "none"
}

resource "aws_cloudfront_cache_policy" "this" {
  name    = "${local.policy_name}-cache"
  comment = "Cache policy for ${var.domain_name}."

  min_ttl     = 0
  default_ttl = 300
  max_ttl     = 31536000

  parameters_in_cache_key_and_forwarded_to_origin {
    enable_accept_encoding_brotli = true
    enable_accept_encoding_gzip   = true

    headers_config {
      header_behavior = "whitelist"

      headers {
        items = var.forward_host ? ["Host"] : ["Origin"]
      }
    }

    cookies_config {
      cookie_behavior = "none"
    }

    query_strings_config {
      query_string_behavior = local.query_string_behavior
    }
  }
}

resource "aws_cloudfront_origin_request_policy" "this" {
  name    = "${local.policy_name}-origin-request"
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
    cookie_behavior = "none"
  }

  query_strings_config {
    query_string_behavior = local.query_string_behavior
  }
}

resource "aws_cloudfront_function" "normalize_url" {
  provider = aws.virginia
  count    = var.normalize_double_slashes ? 1 : 0

  name    = "${replace(var.domain_name, ".", "-")}-normalize-url"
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
  count = var.is_s3_origin ? 1 : 0

  name                              = var.domain_name
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

resource "aws_cloudfront_distribution" "s3_cloudfront" {
  enabled = true
  origin {
    domain_name              = var.domain_endpoint
    origin_id                = local.s3_origin_id
    origin_path              = var.origin_path
    origin_access_control_id = var.is_s3_origin ? aws_cloudfront_origin_access_control.s3[0].id : null

    dynamic "custom_origin_config" {
      for_each = var.is_s3_origin ? [] : [1]
      content {
        http_port              = 80
        https_port             = 443
        origin_protocol_policy = var.origin_protocol_policy
        origin_ssl_protocols   = ["TLSv1.2"]
      }
    }
  }

  aliases = [var.domain_name]

  price_class = "PriceClass_100"

  default_cache_behavior {
    allowed_methods        = ["GET", "HEAD", "OPTIONS"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = local.s3_origin_id
    viewer_protocol_policy = "redirect-to-https"

    cache_policy_id          = aws_cloudfront_cache_policy.this.id
    origin_request_policy_id = aws_cloudfront_origin_request_policy.this.id

    compress = true

    dynamic "function_association" {
      for_each = var.normalize_double_slashes ? [1] : []
      content {
        event_type   = "viewer-request"
        function_arn = aws_cloudfront_function.normalize_url[0].arn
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
}

resource "aws_cloudfront_monitoring_subscription" "this" {
  count           = var.enable_additional_metrics ? 1 : 0
  distribution_id = aws_cloudfront_distribution.s3_cloudfront.id

  monitoring_subscription {
    realtime_metrics_subscription_config {
      realtime_metrics_subscription_status = "Enabled"
    }
  }
}
