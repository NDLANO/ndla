locals {
  env_name            = "staging"
  aws_region          = "eu-west-1"
  domain_name         = "${local.env_name}.api.ndla.no"
  ingress_domain_name = "ae26599e585564e9aabecd0f40192e09-1299334580.eu-west-1.elb.amazonaws.com"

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
  min_worker_instances = 5

  additional_kubelet_extra_args = join(" ", [
    "--runtime-cgroups=/kube.slice",
    "--eviction-hard=memory.available<500Mi,nodefs.available<10%,nodefs.inodesFree<5%",
    "--system-reserved=cpu=500m,memory=1Gi",
    "--kube-reserved=cpu=1000m,memory=1Gi",
    "--kube-reserved-cgroup=/kube.slice",
    "--system-reserved-cgroup=/system.slice"
  ])
}

module "staging" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    draft_api_instance_type   = "db.t3.small"
    article_api_instance_type = "db.t3.small"
  }

  domain_name         = local.domain_name
  ingress_domain_name = local.ingress_domain_name

  instance_type_list            = local.instance_type_list
  spot_price                    = local.spot_price
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
}

module "kubernetes" {
  source     = "../kubernetes"
  env_name   = local.env_name

  new_elasticsearch = var.new_elasticsearch
}
