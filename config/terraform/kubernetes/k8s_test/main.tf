locals {
  env_name = "k8s_test"
  aws_region = "eu-west-1"

  domain_name = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "a9e186eb71d8611e9b9eb06686050af8-278003702.eu-west-1.elb.amazonaws.com"

  instance_type = "t3.xlarge"
  desired_num_instances = 3
}

module "k8s_test" {
  source = "../environment"
  env_name = "${local.env_name}"
  aws_region = "${local.aws_region}"

  db_components = {
    article_api_instance_type = "db.t2.micro"
  }

  domain_name = "${local.domain_name}"
  ingress_domain_name = "${local.ingress_domain_name}"

  instance_type = "${local.instance_type}"
  desired_capacity = "${local.desired_num_instances}"
}