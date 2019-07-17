module "editorial-frontend-component" {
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

  component_name                    = "editorial-frontend"
  friendly_url_names                = ["ed"]
  autoscaling_health_check_function = lookup(var.health_check_override_map, "editorial-frontend", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.nonsearch_component_instance_profile.id
  certificate_arn                   = element(local.cert_list, 0)
  instance_type                     = "t3.micro"
  root_fs_size_gb                   = "16"
}

module "editorial-frontend-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "editorial-frontend"
  autoscaling_group_instance_name = module.editorial-frontend-component.autoscaling_group_name
}

# Can be added when going live.
resource "aws_route53_record" "ed" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  name    = "ed"
  type    = "A"

  alias {
    name                   = module.editorial-frontend-component.elb_dns_name
    zone_id                = module.editorial-frontend-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

