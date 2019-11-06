locals {
  env_name                      = "staging"
  aws_region                    = "eu-west-1"
  domain_name                   = "${local.env_name}.api.ndla.no"
  ingress_domain_name           = "a4c1af7a2bf4f11e987090a297b35954-1158396618.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "aa96387b8ddd711e99feb0a4dba3b87b-349531064.eu-west-1.elb.amazonaws.com"
  spot_price                    = "0.214"
  instance_type                 = "m5.xlarge"
  max_worker_instances          = 15
  min_worker_instances          = 5

  additional_kubelet_extra_args = join(" ", [
    "--runtime-cgroups=/kube.slice",
    "--eviction-hard=\"memory.available<500Mi,nodefs.available<10%,nodefs.inodesFree<5%\"",
    "--system-reserved=\"cpu=500m,memory=1Gi\"",
    "--kube-reserved=\"cpu=1000m,memory=1Gi\"",
    "--kube-reserved-cgroup=/kube.slice",
    "--system-reserved-cgroup=/system.slice",
    "--enforce-node-allocatable=pods,kube-reserved,system-reserved"
  ])
}

module "staging" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  elasticsearch_instance_types = {
    "search-api" = "c4.large.elasticsearch"
  }

  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type                 = local.instance_type
  spot_price                    = local.spot_price
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
}

