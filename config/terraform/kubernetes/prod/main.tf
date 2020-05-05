locals {
  env_name                      = "prod"
  aws_region                    = "eu-west-1"
  domain_name                   = "api.ndla.no"
  ingress_domain_name           = "a4822fa89c23811e9b4db06527ec6619-1517856553.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "a55d29c2b0c3411ea9d5002eaf56742d-860539170.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "m5.xlarge",
    "t3a.xlarge",
    "m5a.xlarge",
    "t3.xlarge",
    "r5a.xlarge",
    "r5.xlarge"
  ]
  max_worker_instances = 40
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

module "prod" {
  source     = "../environment"
  env_name   = local.env_name
  aws_region = local.aws_region

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  keep_old_elasticsearch = false
  env-zone-id-override   = aws_route53_zone.ndla-no.zone_id

  domain_name                   = local.domain_name
  ingress_domain_name           = local.ingress_domain_name
  dashboard_ingress_domain_name = local.dashboard_ingress_domain_name

  instance_type_list            = local.instance_type_list
  spot_price                    = local.spot_price
  max_worker_instances          = local.max_worker_instances
  min_worker_instances          = local.min_worker_instances
  additional_kubelet_extra_args = local.additional_kubelet_extra_args
}
