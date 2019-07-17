module "draft-api-component" {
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

  component_name                    = "draft-api"
  autoscaling_health_check_function = lookup(var.health_check_override_map, "draft-api", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.searchcomponent_with_s3_instance_profile.id
  instance_type                     = var.env_name == "prod" || var.env_name == "staging" ? "t3.medium" : "t3.micro"
}

module "draft-api-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "draft-api"
  autoscaling_group_instance_name = module.draft-api-component.autoscaling_group_name
}

module "draft-api-autoscaling-latency" {
  source   = "./autoscaling_elb_scaling_rules"
  env_name = var.env_name

  component_name                  = "draft-api-latency"
  scaling_type                    = "latency"
  autoscaling_group_instance_name = module.draft-api-component.autoscaling_group_name
  load_balancer_name              = module.draft-api-component.elb_name
}

module "draft-api-elasticsearch" {
  source = "./elasticsearch"

  elasticsearch_version = "6.0"
  env_name              = var.env_name
  component_name        = "draft-api"
  route53_id            = aws_route53_zone.private.id
}

module "draft-api-postgres" {
  source = "./postgres"

  env_name       = var.env_name
  component_name = "draft-api"
  timestamp      = var.timestamp

  postgres_password = var.postgres_password

  vpc_id  = aws_vpc.vpc.id
  subnets = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  source_security_group_id = module.draft-api-component.instance_security_group_id
  route53_id               = aws_route53_zone.private.id
  route53_zone_name        = aws_route53_zone.private.name
  alarms_sns_topic_arn     = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

output "draft-api-postgres" {
  value = module.draft-api-postgres.database-details
}

output "draft-api-endpoint" {
  value = module.draft-api-component.endpoint
}

