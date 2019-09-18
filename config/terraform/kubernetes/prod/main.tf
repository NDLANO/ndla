locals {
  env_name   = "prod"
  aws_region = "eu-west-1"

  domain_name                   = "api.ndla.no"
  ingress_domain_name           = "a4822fa89c23811e9b4db06527ec6619-1517856553.eu-west-1.elb.amazonaws.com"
  dashboard_ingress_domain_name = "a9505e0ddc27e11e9b4db06527ec6619-1717518005.eu-west-1.elb.amazonaws.com"

  spot_price                    = "0.214"
  instance_type                 = "m5.xlarge"
  additional_kubelet_extra_args = "--kube-reserved memory=1Gi,ephemeral-storage=1Gi --system-reserved memory=1Gi,ephemeral-storage=1Gi --eviction-hard memory.available<500Mi,nodefs.available<10%"
  max_worker_instances          = 40
  min_worker_instances          = 5
}

module "prod" {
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
