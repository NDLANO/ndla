locals {
  env_name   = "test"
  aws_region = "eu-west-1"

  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "a3e60b0b19ec74fa788e95c2aaa3ac3c-66620043.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "t3a.2xlarge",
    "t3.2xlarge",
    "m5a.2xlarge",
    "m5.2xlarge",
    "r5a.2xlarge",
    "r5.2xlarge"
  ]
  max_worker_instances = 20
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

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  instance_type_list            = local.instance_type_list
  spot_price                    = local.spot_price
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances

  enable_matomo     = true
}

module "kubernetes" {
  source     = "../kubernetes"
  env_name   = local.env_name

  enable_matomo     = true
  new_elasticsearch = var.new_elasticsearch
}


