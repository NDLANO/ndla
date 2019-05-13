locals {
  env_name = "spoletest"
  aws_region = "eu-west-1"

  domain_name = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "afc872152724c11e99a000286ec7df32-1512481370.eu-west-1.elb.amazonaws.com"

  instance_type = "t3.medium"
  max_worker_instances = 15
}

module "spoletest" {
  source = "../environment"
  env_name = "${local.env_name}"
  aws_region = "${local.aws_region}"

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  domain_name = "${local.domain_name}"
  ingress_domain_name = "${local.ingress_domain_name}"

  instance_type = "${local.instance_type}"
  max_worker_instances = "${local.max_worker_instances}"
}

