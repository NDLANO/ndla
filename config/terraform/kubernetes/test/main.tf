locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name                   = "${local.env_name}.api.ndla.no"
  ingress_domain_name           = "a5363cb4d553811e9a13a0a9b634f8bb-2051421160.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "a359e3a76ddc511e9b5ca0646a9ff738-978555064.eu-west-1.elb.amazonaws.com"

  spot_price                    = "0.0912"
  instance_type                 = "t3.large"
  additional_kubelet_extra_args = "--kube-reserved memory=0.3Gi,ephemeral-storage=1Gi --system-reserved memory=0.2Gi,ephemeral-storage=1Gi --eviction-hard memory.available<200Mi,nodefs.available<10%"
  max_worker_instances          = 15
  min_worker_instances          = 4
}

module "test" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  users                         = aws_iam_user.iam-users
  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type                 = local.instance_type
  spot_price                    = local.spot_price
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
}

