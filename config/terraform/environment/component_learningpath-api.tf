module "learningpath-api-component" {
  source = "./component"

  env_name = "${var.env_name}"
  component_name = "learningpath-api"
  health_check_type = "${lookup(var.health_check_override_map, "learningpath-api", "ELB")}" # Opportunity to override when deploying for the first time  ami_id = "${var.aws_ubuntu_ami}"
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

  autoscaling_sns_arn = "${aws_sns_topic.autoscaling.arn}"
  deployment_sns_arn = "${aws_sns_topic.codedeploy_messages.arn}"

  instance_profile_id = "${aws_iam_instance_profile.searchcomponent_without_s3_instance_profile.id}"
  codedeploy_service_role = "${aws_iam_role.codedeploy_service_role.arn}"
}

module "learningpath-api-elasticsearch" {
  source = "./elasticsearch"

  env_name = "${var.env_name}"
  component_name = "learningpath-api"
  route53_id = "${aws_route53_zone.private.id}"
  elasticsearch_version = "2.3"
}

module "learningpath-api-postgres" {
  source = "./postgres"

  env_name = "${var.env_name}"
  component_name = "learningpath-api"
  timestamp = "${var.timestamp}"

  postgres_password = "${var.postgres_password}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"

  source_security_group_id = "${module.learningpath-api-component.instance_security_group_id}"

  route53_id = "${aws_route53_zone.private.id}"
  route53_zone_name = "${aws_route53_zone.private.name}"
}

output "learningpath-api-postgres" {
  value = "${module.learningpath-api-postgres.database-details}"
}

output "learningpath-api-endpoint" {
  value = "${module.learningpath-api-component.endpoint}"
}
