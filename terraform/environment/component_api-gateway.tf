resource "aws_route53_record" "root_record_env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "api.${local.dns_root_domain}"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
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

// TODO: Only for testing during deployment, remove in cleanup
resource "aws_route53_record" "kgtw-env" {
  count   = local.create_dns_records && var.kgateway_ingress_domain_name != "" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[0].id
  name    = "kgtw.${local.dns_root_domain}"
  type    = "A"

  alias {
    name                   = var.kgateway_ingress_domain_name
    zone_id                = "Z2IFOLAFXWLO4F"
    evaluate_target_health = true
  }
}
