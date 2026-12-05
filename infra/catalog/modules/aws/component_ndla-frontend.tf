locals {
  frontend_base_domain = var.env_name == "prod" ? "ndla.no" : "${var.env_name}.ndla.no"
  frontend_aliases = [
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

  frontend_alias_target = {
    name                   = module.frontend_cloudfront.cloudfront_domain_name
    zone_id                = module.frontend_cloudfront.cloudfront_hosted_zone_id
    evaluate_target_health = false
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

module "frontend_cloudfront" {
  source = "./cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  depends_on = [aws_cloudwatch_log_resource_policy.cloudfront_vended_logs]

  env_name                = var.env_name
  name                    = "frontend"
  domain_name             = local.frontend_base_domain
  additional_domain_names = local.frontend_aliases
  origin_domain_name      = local.ingress_domain_name
  zone_id                 = data.aws_route53_zone.env-ndla-no.zone_id

  origin_protocol_policy = "https-only"
  allowed_methods        = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]

  default_ttl = 0
  max_ttl     = 86400

  cache_key_cookies    = ["ndla_session_expires_at_v2", "feide_id_token"]
  forward_query_string = true
  forward_cookies      = true
  forward_host         = true

  viewer_request_function_arn = aws_cloudfront_function.frontend_restricted[0].arn

  enable_access_logs        = true
  enable_additional_metrics = true
}
