module "api-gateway-postgres" {
  source = "./database"

  name     = "api-gateway"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  #security_group_id = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class = lookup(
    var.db_components,
    "api_gateway_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

resource "aws_route53_record" "root_record" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.public.zone_id
  name    = local.domain_name
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "root_record_env" {
  count   = local.create_dns_records && var.env_name != "prod" ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "api"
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
  parameter_group_name = "default.redis5.0"
  engine_version       = "5.0.0"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.api-gateway-redis-subnet.name
  #security_group_ids = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  security_group_ids = [aws_security_group.worker_group_sg.id]
}

