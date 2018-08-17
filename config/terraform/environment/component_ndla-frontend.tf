module "ndla-frontend-component" {
  source = "./component_public"

  env_name = "${var.env_name}"
  accesslogs_bucketname = "${var.env_name}${var.elb_accesslogs_bucketname_suffix}"
  vpc_id = "${aws_vpc.vpc.id}"
  management_cidr = "${var.management_cidr}"
  vpc_cidr = "${var.vpc_cidr}"
  private_subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  public_subnets = "${aws_subnet.public_a.id},${aws_subnet.public_b.id}"
  route53_private_zone_id = "${aws_route53_zone.private.id}"
  route53_public_zone_id = "${aws_route53_zone.public.id}"
  route53_public_zone_name = "${aws_route53_zone.public.name}"
  deployment_notification_arn = "${aws_sns_topic.codedeploy_messages.arn}"
  autoscaling_notification_arn = "${aws_sns_topic.autoscaling.arn}"
  codedeploy_auth_role = "${aws_iam_role.codedeploy_service_role.arn}"

  component_name = "ndla-frontend"
  route53_public_url_name = "www"
  autoscaling_health_check_function = "${lookup(var.health_check_override_map, "ndla-frontend", "ELB")}" # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id = "${aws_iam_instance_profile.nonsearch_component_instance_profile.id}"
  certificate_name = "ndla-frontend.${local.domain_with_env}api.ndla.no"
  additional_domains = "${local.additional_domains}"
  additional_zoneids = "${local.additional_zoneids}"
}

module "ndla-frontend-autoscaling" {
  source = "./autoscaling_scaling_rules"
  env_name = "${var.env_name}"

  component_name = "ndla-frontend"
  autoscaling_group_instance_name = "${module.ndla-frontend-component.autoscaling_group_name}"
}

# If prod, map it to root of domain as well
resource "aws_route53_record" "friendly_record" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  name    = "www"
  type    = "A"

  alias {
    name                   = "${module.ndla-frontend-component.elb_dns_name}"
    zone_id                = "${module.ndla-frontend-component.elb_dns_zone_id}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "friendly_root_record" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  zone_id = "${element(module.route53_dns.ndla-no_zone_id, 0)}"
  name    = ""
  type    = "A"

  alias {
    name                   = "${module.ndla-frontend-component.elb_dns_name}"
    zone_id                = "${module.ndla-frontend-component.elb_dns_zone_id}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "beta" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  zone_id = "${aws_route53_zone.beta.id}"
  name    = "beta.ndla.no"
  type    = "A"

  alias {
    name                   = "${module.ndla-frontend-component.elb_dns_name}"
    zone_id                = "${module.ndla-frontend-component.elb_dns_zone_id}"
    evaluate_target_health = true
  }
}
