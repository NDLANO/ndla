locals {
  env_name   = "ff"
  aws_region = "eu-west-1"

  domain_name                   = "${local.env_name}.api.ndla.no"
  ingress_domain_name           = "ada2601b7ef2511e99b220a9bf7678df-628452150.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "ad5e01948ef2311e99b220a9bf7678df-1682241310.eu-west-1.elb.amazonaws.com"

  spot_price                    = "0.0456"
  instance_type                 = "t3.medium"
  additional_kubelet_extra_args = "--kube-reserved memory=0.3Gi,ephemeral-storage=1Gi --system-reserved memory=0.2Gi,ephemeral-storage=1Gi --eviction-hard memory.available<200Mi,nodefs.available<10%"
  max_worker_instances          = 15
  min_worker_instances          = 3
}

module "ff" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type                 = local.instance_type
  spot_price                    = local.spot_price
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
}

