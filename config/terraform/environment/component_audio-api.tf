module "audio-api-component" {
  source = "./component"

  env_name = "${var.env_name}"
  component_name = "audio-api"
  health_check_type = "${lookup(var.health_check_override_map, "audio-api", "ELB")}" # Opportunity to override when deploying for the first time  ami_id = "${var.aws_ubuntu_ami}"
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

  instance_profile_id = "${aws_iam_instance_profile.searchcomponent_with_s3_instance_profile.id}"
  codedeploy_service_role = "${aws_iam_role.codedeploy_service_role.arn}"
}

module "audio-api-elasticsearch" {
  source = "./elasticsearch"

  env_name = "${var.env_name}"
  component_name = "audio-api"
  route53_id = "${aws_route53_zone.private.id}"
  elasticsearch_version = "2.3"
}

module "audio-api-postgres" {
  source = "./postgres"

  env_name = "${var.env_name}"
  component_name = "audio-api"
  timestamp = "${var.timestamp}"

  postgres_password = "${var.postgres_password}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"

  source_security_group_id = "${module.audio-api-component.instance_security_group_id}"

  route53_id = "${aws_route53_zone.private.id}"
  route53_zone_name = "${aws_route53_zone.private.name}"
}

output "audio-api-postgres" {
  value = "${module.audio-api-postgres.database-details}"
}

module "audio-api-s3" {
  source = "./s3_comp"

  env_name = "${var.env_name}"
  bucket_name = "audio.ndla"

  force_destroy = false
}

output "audio-api-s3" {
  value = "${module.audio-api-s3.bucket-name}"
}

output "audio-api-endpoint" {
  value = "${module.audio-api-component.endpoint}"
}