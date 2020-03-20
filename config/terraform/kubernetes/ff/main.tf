locals {
  env_name   = "ff"
  aws_region = "eu-west-1"

  domain_name                   = "${local.env_name}.api.ndla.no"
  ingress_domain_name           = "ada2601b7ef2511e99b220a9bf7678df-628452150.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "ad5e01948ef2311e99b220a9bf7678df-1682241310.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "m5.xlarge",
    "t3a.xlarge",
    "m5a.xlarge",
    "t3.xlarge",
    "r5a.xlarge",
    "r5.xlarge"
  ]
  additional_kubelet_extra_args = join(" ", [
    "--runtime-cgroups=/kube.slice",
    "--eviction-hard=memory.available<500Mi,nodefs.available<10%,nodefs.inodesFree<5%",
    "--system-reserved=cpu=300m,memory=1Gi",
    "--kube-reserved=cpu=500m,memory=1Gi",
    "--kube-reserved-cgroup=/kube.slice",
    "--system-reserved-cgroup=/system.slice"
  ])
  max_worker_instances = 30
  min_worker_instances = 3
}

module "ff" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name
  keep_old_elasticsearch        = false

  instance_type_list            = local.instance_type_list
  spot_price                    = local.spot_price
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
}

