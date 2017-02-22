module "image-api-component" {
  source = "./component"

  env_name = "${var.env_name}"
  component_name = "image-api"
  health_check_type = "${lookup(var.health_check_override_map, "image-api", "ELB")}" # Opportunity to override when deploying for the first time  ami_id = "${var.aws_ubuntu_ami}"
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

module "image-api-elasticsearch" {
  source = "./elasticsearch"

  env_name = "${var.env_name}"
  component_name = "image-api"
  route53_id = "${aws_route53_zone.private.id}"
  elasticsearch_version = "2.3"
}

module "image-api-postgres" {
  source = "./postgres"

  env_name = "${var.env_name}"
  component_name = "image-api"
  timestamp = "${var.timestamp}"

  postgres_password = "${var.postgres_password}"

  vpc_id = "${aws_vpc.vpc.id}"
  subnets = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"

  source_security_group_id = "${module.image-api-component.instance_security_group_id}"

  route53_id = "${aws_route53_zone.private.id}"
  route53_zone_name = "${aws_route53_zone.private.name}"
}

output "image-api-postgres" {
  value = "${module.image-api-postgres.database-details}"
}

module "image-api-s3" {
  source = "./s3_comp"

  env_name = "${var.env_name}"
  bucket_name = "images.ndla"

  force_destroy = false
}

resource "aws_s3_bucket" "local_images_s3_bucket" {
  count = "${var.env_name == "test" ? 1 : 0}"
  bucket = "local.images.ndla"
  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.images.ndla"
  }
}


output "image-api-s3" {
  value = "${module.image-api-s3.bucket-name}"
}

output "image-api-endpoint" {
  value = "${module.image-api-component.endpoint}"
}