module "listing-api-component" {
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

  component_name                    = "listing-api"
  autoscaling_health_check_function = lookup(var.health_check_override_map, "listing-api", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.searchcomponent_without_s3_instance_profile.id
  instance_type                     = "t3.micro"
}

module "listing-api-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "listing-api"
  autoscaling_group_instance_name = module.listing-api-component.autoscaling_group_name
}

module "listing-api-autoscaling-latency" {
  source   = "./autoscaling_elb_scaling_rules"
  env_name = var.env_name

  component_name                  = "listing-api-latency"
  scaling_type                    = "latency"
  load_balancer_name              = module.listing-api-component.elb_name
  autoscaling_group_instance_name = module.listing-api-component.autoscaling_group_name
}

module "listing-api-postgres" {
  source = "./postgres"

  env_name       = var.env_name
  component_name = "listing-api"
  timestamp      = var.timestamp

  postgres_password = var.postgres_password

  vpc_id  = aws_vpc.vpc.id
  subnets = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  source_security_group_id = module.listing-api-component.instance_security_group_id

  route53_id           = aws_route53_zone.private.id
  route53_zone_name    = aws_route53_zone.private.name
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "listing-api-elasticsearch" {
  source = "./elasticsearch"

  elasticsearch_version = "6.0"
  env_name              = var.env_name
  component_name        = "listing-api"
  route53_id            = aws_route53_zone.private.id
}

output "listing-api-postgres" {
  value = module.listing-api-postgres.database-details
}

output "listing-api-endpoint" {
  value = module.listing-api-component.endpoint
}

