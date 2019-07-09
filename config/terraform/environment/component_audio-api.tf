module "audio-api-component" {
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

  component_name                    = "audio-api"
  autoscaling_health_check_function = lookup(var.health_check_override_map, "audio-api", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.searchcomponent_with_s3_instance_profile.id
  instance_type                     = var.env_name == "prod" || var.env_name == "staging" ? "t3.medium" : "t3.micro"
}

module "audio-api-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "audio-api"
  autoscaling_group_instance_name = module.audio-api-component.autoscaling_group_name
}

module "audio-api-autoscaling-latency" {
  source   = "./autoscaling_elb_scaling_rules"
  env_name = var.env_name

  component_name                  = "audio-api-latency"
  scaling_type                    = "latency"
  autoscaling_group_instance_name = module.audio-api-component.autoscaling_group_name
  load_balancer_name              = module.audio-api-component.elb_name
}

module "audio-api-elasticsearch" {
  source = "./elasticsearch"

  elasticsearch_version = "6.0"
  env_name              = var.env_name
  component_name        = "audio-api"
  route53_id            = aws_route53_zone.private.id
}

module "audio-api-postgres" {
  source = "./postgres"

  env_name       = var.env_name
  component_name = "audio-api"
  timestamp      = var.timestamp

  postgres_password = var.postgres_password

  vpc_id  = aws_vpc.vpc.id
  subnets = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  source_security_group_id = module.audio-api-component.instance_security_group_id

  route53_id           = aws_route53_zone.private.id
  route53_zone_name    = aws_route53_zone.private.name
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

output "audio-api-postgres" {
  value = module.audio-api-postgres.database-details
}

module "audio-api-s3" {
  source = "./s3_comp"

  env_name    = var.env_name
  bucket_name = "audio.ndla"

  force_destroy = false
}

output "audio-api-s3" {
  value = module.audio-api-s3.bucket-name
}

output "audio-api-endpoint" {
  value = module.audio-api-component.endpoint
}

