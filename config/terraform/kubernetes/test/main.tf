locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "a5363cb4d553811e9a13a0a9b634f8bb-2051421160.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "aa92b5c4eb9af11e9af6106d31b9125e-43279446.eu-west-1.elb.amazonaws.com"

  spot_price                    = "0.0456"
  instance_type                 = "t3.medium"
  additional_kubelet_extra_args = "--node-labels=kubernetes.io/lifecycle=spot"
  max_worker_instances          = 15
}

module "test" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type                 = local.instance_type
  spot_price                    = local.spot_price
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
  max_worker_instances          = local.max_worker_instances
}

