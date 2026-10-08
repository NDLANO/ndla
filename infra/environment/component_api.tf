locals {
  api_domain = "api.${local.dns_root_domain}"
}

module "api_cloudfront" {
  count  = local.create_dns_records ? 1 : 0
  source = "./cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  depends_on = [aws_cloudwatch_log_resource_policy.cloudfront_vended_logs]

  env_name           = var.env_name
  name               = "api"
  domain_name        = local.api_domain
  origin_domain_name = var.ingress_domain_name
  zone_id            = aws_route53_zone.env-ndla-no[0].zone_id

  origin_protocol_policy = "https-only"
  // Try to match Gateway's timeout and keepalive
  origin_read_timeout      = 120
  origin_keepalive_timeout = 10

  allowed_methods = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
  is_ipv6_enabled = true

  cache_key_headers    = ["Authorization", "FeideAuthorization", "Ndla-Bypass-Cache", "VersionHash"]
  forward_query_string = true
  forward_cookies      = true
  forward_host         = true

  enable_access_logs        = true
  enable_additional_metrics = true

  enable_waf               = true
  waf_trusted_ip_addresses = [for ip in module.vpc.nat_public_ips : "${ip}/32"]
  waf_allow_upptime_bot    = true
}

resource "aws_route53_record" "api" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = local.api_domain
  type    = "A"

  alias {
    name                   = module.api_cloudfront[0].cloudfront_domain_name
    zone_id                = module.api_cloudfront[0].cloudfront_hosted_zone_id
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
  node_type            = "cache.t4g.medium"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  engine_version       = "7.1"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.api-gateway-redis-subnet.name
  security_group_ids   = [aws_security_group.worker_group_sg.id]
}
