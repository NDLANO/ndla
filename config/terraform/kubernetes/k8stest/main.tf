locals {
  env_name = "k8stest"
  aws_region = "eu-west-1"

  domain_name = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "a057a142430f811e98d320ac0eec0e65-1799159730.eu-west-1.elb.amazonaws.com"

  instance_type = "t3.medium"
  desired_num_instances = 8
}

module "k8stest" {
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