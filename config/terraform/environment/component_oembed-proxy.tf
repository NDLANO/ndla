module "oembed-proxy-component" {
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

  component_name                    = "oembed-proxy"
  autoscaling_health_check_function = lookup(var.health_check_override_map, "oembed-proxy", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.nonsearch_component_instance_profile.id
  instance_type                     = var.env_name == "prod" || var.env_name == "staging" ? "t3.medium" : "t3.micro"
}

module "oembed-proxy-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "oembed-proxy"
  autoscaling_group_instance_name = module.oembed-proxy-component.autoscaling_group_name
}

module "oembed-proxy-autoscaling-latency" {
  source   = "./autoscaling_elb_scaling_rules"
  env_name = var.env_name

  component_name                  = "oembed-proxy-latency"
  scaling_type                    = "latency"
  load_balancer_name              = module.oembed-proxy-component.elb_name
  autoscaling_group_instance_name = module.oembed-proxy-component.autoscaling_group_name
}

output "oembed-proxy-endpoint" {
  value = module.oembed-proxy-component.endpoint
}

