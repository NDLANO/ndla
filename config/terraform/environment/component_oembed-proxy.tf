module "oembed-proxy-component" {
  source = "./component"

  env_name = "${var.env_name}"
  component_name = "oembed-proxy"
  health_check_type = "${lookup(var.health_check_override_map, "oembed-proxy", "ELB")}" # Opportunity to override when deploying for the first time

  ami_id = "${var.aws_ubuntu_ami}"
  userdata_instance_path = "${var.cloudinit_path}"

  accesslogs_bucketname = "${var.env_name}${var.elb_accesslogs_bucketname}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  elb_subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  route53_id = "${aws_route53_zone.private.id}"
  route53_name = "${aws_route53_zone.private.name}"

  management_cidr = "${var.management_cidr}"
  elb_ingress_cidr = "${var.vpc_cidr}"

  deployment_sns_arn = "${aws_sns_topic.codedeploy_messages.arn}"
  autoscaling_sns_arn = "${aws_sns_topic.autoscaling.arn}"

  instance_profile_id = "${aws_iam_instance_profile.nonsearch_component_instance_profile.id}"
  codedeploy_service_role = "${aws_iam_role.codedeploy_service_role.arn}"
}

output "oembed-proxy-endpoint" {
  value = "${module.oembed-proxy-component.endpoint}"
}