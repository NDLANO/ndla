module "monitoring-component" {
  source = "./component"

  env_name = "${var.env_name}"
  component_name = "monitoring"
  health_check_type = "${lookup(var.health_check_override_map, "monitoring", "ELB")}" # Opportunity to override when deploying for the first time
  ami_id = "${var.aws_ubuntu_ami}"
  userdata_instance_path = "${var.cloudinit_path}"

  accesslogs_bucketname = "${var.env_name}${var.elb_accesslogs_bucketname}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  elb_subnets = "${aws_subnet.public_a.id},${aws_subnet.public_b.id}"
  route53_id = "${aws_route53_zone.private.id}"
  route53_name = "${aws_route53_zone.private.name}"

  management_cidr = "${var.management_cidr}"
  elb_ingress_cidr = "${var.global_cidr}"

  internal_elb = false

  deployment_sns_arn = "${aws_sns_topic.codedeploy_messages.arn}"
  autoscaling_sns_arn = "${aws_sns_topic.autoscaling.arn}"

  instance_profile_id = "${aws_iam_instance_profile.nonsearch_component_instance_profile.id}"
  codedeploy_service_role = "${aws_iam_role.codedeploy_service_role.arn}"

  health_port_and_endpoint= "80/login"

  autoscaling_max_size = 1
  autoscaling_min_size = 1

  resource_count = "${var.env_name == "test" ? 1 : 0}"
}

module "monitoring-postgres" {
  source = "./postgres"

  env_name = "${var.env_name}"
  component_name = "monitoring"
  timestamp = "${var.timestamp}"

  postgres_password = "${var.postgres_password}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"

  source_security_group_id = "${module.monitoring-component.instance_security_group_id}"

  route53_id = "${aws_route53_zone.private.id}"
  route53_zone_name = "${aws_route53_zone.private.name}"

  resource_count = "${var.env_name == "test" ? 1 : 0}"
}

output "monitoring-postgres" {
  value = "${module.monitoring-postgres.database-details}"
}

output "monitoring-endpoint" {
  value = "${module.monitoring-component.endpoint}"
}
