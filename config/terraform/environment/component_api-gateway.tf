module "api-gateway-component" {
  source = "./component_public"

  env_name                     = var.env_name
  accesslogs_bucketname        = "${var.env_name}${var.elb_accesslogs_bucketname_suffix}"
  vpc_id                       = aws_vpc.vpc.id
  management_cidr              = var.management_cidr
  vpc_cidr                     = var.vpc_cidr
  private_subnets              = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  public_subnets               = "${aws_subnet.public_a.id},${aws_subnet.public_b.id}"
  route53_private_zone_id      = aws_route53_zone.private.id
  route53_public_zone_id       = aws_route53_zone.public.id
  route53_public_zone_name     = aws_route53_zone.public.name
  deployment_notification_arn  = aws_sns_topic.codedeploy_messages.arn
  autoscaling_notification_arn = aws_sns_topic.autoscaling.arn
  codedeploy_auth_role         = aws_iam_role.codedeploy_service_role.arn

  component_name                    = "api-gateway"
  friendly_url_names                = ["api"]
  autoscaling_health_check_function = lookup(var.health_check_override_map, "api-gateway", "ELB") # Opportunity to override when deploying for the first time
  health_port_and_endpoint          = "HTTP:8001/status"
  system_auth_instance_profile_id   = aws_iam_instance_profile.elb_certificatemanagement_with_s3_instance_profile.id
  certificate_arn                   = element(local.cert_list, 0)
  instance_type                     = var.env_name == "prod" || var.env_name == "staging" ? "t3.medium" : "t3.micro"
}

module "api-gateway-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "api-gateway"
  autoscaling_group_instance_name = module.api-gateway-component.autoscaling_group_name
  scaling_type                    = "network_in"
}

# Allow ELB to access Kong admin API
resource "aws_security_group_rule" "api-gateway-instance-kong-admin-port" {
  type      = "ingress"
  from_port = 8001
  to_port   = 8001
  protocol  = "tcp"

  security_group_id        = module.api-gateway-component.instance_security_group_id
  source_security_group_id = module.api-gateway-component.elb_security_group_id
}

resource "aws_security_group_rule" "api-gateway-elb-kong-admin-port" {
  type      = "ingress"
  from_port = 8001
  to_port   = 8001
  protocol  = "tcp"

  security_group_id = module.api-gateway-component.elb_security_group_id
  cidr_blocks       = [var.private_cidr_a, var.private_cidr_b]
}

resource "aws_security_group_rule" "api-gateway-cluster-comm-port-tcp" {
  type      = "ingress"
  from_port = 7946
  to_port   = 7946
  protocol  = "tcp"

  security_group_id        = module.api-gateway-component.instance_security_group_id
  source_security_group_id = module.api-gateway-component.instance_security_group_id
}

resource "aws_security_group_rule" "api-gateway-cluster-comm-port-udp" {
  type      = "ingress"
  from_port = 7946
  to_port   = 7946
  protocol  = "udp"

  security_group_id        = module.api-gateway-component.instance_security_group_id
  source_security_group_id = module.api-gateway-component.instance_security_group_id
}

resource "aws_security_group" "redis-security-group" {
  name        = "${var.env_name}.redis_security_group.ndla"
  description = "Security rules for redis"
  vpc_id      = aws_vpc.vpc.id

  # Allow inbound trafic on port 6379
  ingress {
    protocol        = "tcp"
    from_port       = 6379
    to_port         = 6379
    security_groups = [module.api-gateway-component.instance_security_group_id]
  }
}

resource "aws_elasticache_subnet_group" "redis-subnet" {
  name       = "redis-subnet-${var.env_name}"
  subnet_ids = concat(aws_subnet.private_a.*.id, aws_subnet.private_b.*.id)
}

resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "gateway-${var.env_name}"
  engine               = "redis"
  node_type            = "cache.t2.medium"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis5.0"
  engine_version       = "5.0.0"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.redis-subnet.name
  security_group_ids   = [aws_security_group.redis-security-group.id]
}

resource "aws_route53_record" "redis-dns" {
  zone_id = aws_route53_zone.private.id
  name    = "redis-${var.env_name}"
  type    = "CNAME"

  ttl     = "300"
  records = [aws_elasticache_cluster.redis.cache_nodes[0].address]
}

module "api-gateway-postgres" {
  source = "./postgres"

  env_name       = var.env_name
  component_name = "api-gateway"
  timestamp      = var.timestamp
  instance_class = "db.t2.micro"

  postgres_password = var.postgres_password

  vpc_id  = aws_vpc.vpc.id
  subnets = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  source_security_group_id = module.api-gateway-component.instance_security_group_id
  route53_id               = aws_route53_zone.private.id
  route53_zone_name        = aws_route53_zone.private.name
  alarms_sns_topic_arn     = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

output "api-gateway-postgres" {
  value = module.api-gateway-postgres.database-details
}

module "api-gateway-s3" {
  source = "./s3_comp"

  env_name    = var.env_name
  bucket_name = "acme-challenges.ndla"

  force_destroy = false
}

output "api-gateway-endpoint" {
  value = module.api-gateway-component.endpoint
}

