locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name                   = "${local.env_name}.api.ndla.no"
  ingress_domain_name           = "a5363cb4d553811e9a13a0a9b634f8bb-2051421160.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "a57f5707c912211eab4fb0adb89ceebb-950959410.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "t3a.xlarge",
    "t3.xlarge",
    "m5a.xlarge",
    "m5.xlarge",
    "r5a.xlarge",
    "r5.xlarge"
  ]
  max_worker_instances = 15
  min_worker_instances = 4
  additional_kubelet_extra_args = join(" ", [
    "--runtime-cgroups=/kube.slice",
    "--eviction-hard=memory.available<500Mi,nodefs.available<10%,nodefs.inodesFree<5%",
    "--system-reserved=cpu=100m,memory=0.2Gi",
    "--kube-reserved=cpu=100m,memory=0.3Gi",
    "--kube-reserved-cgroup=/kube.slice",
    "--system-reserved-cgroup=/system.slice"
  ])
}

module "test" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  keep_old_elasticsearch = false

  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type_list            = local.instance_type_list
  spot_price                    = local.spot_price
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
}




