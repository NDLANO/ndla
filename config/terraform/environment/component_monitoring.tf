module "monitoring-component" {
  source = "./component_private"

  env_name                     = var.env_name
  accesslogs_bucketname        = "${var.env_name}${var.elb_accesslogs_bucketname_suffix}"
  vpc_id                       = aws_vpc.vpc.id
  management_cidr              = var.management_cidr
  vpc_cidr                     = var.vpc_cidr
  private_subnets              = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  route53_private_zone_id      = aws_route53_zone.private.id
  route53_private_zone_name    = aws_route53_zone.private.name
  deployment_notification_arn  = aws_sns_topic.codedeploy_messages.arn
  autoscaling_notification_arn = aws_sns_topic.autoscaling.arn
  codedeploy_auth_role         = aws_iam_role.codedeploy_service_role.arn

  component_name                    = "monitoring"
  autoscaling_health_check_function = lookup(var.health_check_override_map, "monitoring", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.nonsearch_component_instance_profile.id
  health_port_and_endpoint          = "80/login"
  autoscaling_max_size              = 1
  autoscaling_min_size              = 1
  poor_mans_module_count            = var.env_name == "test" ? 1 : 0
}

module "monitoring-postgres" {
  source = "./postgres"

  env_name       = var.env_name
  component_name = "monitoring"
  timestamp      = var.timestamp

  postgres_password = var.postgres_password

  vpc_id  = aws_vpc.vpc.id
  subnets = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  source_security_group_id = module.monitoring-component.instance_security_group_id

  route53_id        = aws_route53_zone.private.id
  route53_zone_name = aws_route53_zone.private.name

  resource_count       = var.env_name == "test" ? 1 : 0
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

output "monitoring-postgres" {
  value = module.monitoring-postgres.database-details
}

output "monitoring-endpoint" {
  value = module.monitoring-component.endpoint
}

