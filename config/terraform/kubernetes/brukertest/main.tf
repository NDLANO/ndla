locals {
  env_name   = "brukertest"
  aws_region = "eu-west-1"

  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "ae9d6f545715511e9816f0661ffbebb7-1616799532.eu-west-1.elb.amazonaws.com"

  spot_price                    = "0.0456"
  instance_type                 = "t3.medium"
  additional_kubelet_extra_args = "--node-labels=kubernetes.io/lifecycle=spot"
  max_worker_instances          = 15
}

module "brukertest" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  instance_type                 = local.instance_type
  spot_price                    = local.spot_price
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
  max_worker_instances          = local.max_worker_instances
}

