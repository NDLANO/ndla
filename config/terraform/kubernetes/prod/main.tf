locals {
  env_name            = "prod"
  aws_region          = "eu-west-1"
  domain_name         = "api.ndla.no"
  ingress_domain_name = "adeadac6f2d6348c0a9c5c19f9e80606-135643192.eu-west-1.elb.amazonaws.com"

  spot_price = "0.282"
  instance_type_list = [
    "t3a.2xlarge",
    "t3.2xlarge",
    "m5a.2xlarge",
    "m5.2xlarge",
    "r5a.2xlarge",
    "r5.2xlarge"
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
    draft_api_instance_type    = "db.t3.small"
    article_api_instance_type  = "db.t3.small"
    taxonomy_api_instance_type = "db.t3.xlarge"
  }

  env-zone-id-override = aws_route53_zone.ndla-no.zone_id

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

  num_pod_replica_overrides = {
    api-gateway       = { min = 7, max = 15 }
    article-api       = { min = 4 }
    article-converter = { min = 6 }
    audio-api         = { min = 4 }
    concept-api       = { min = 4 }
    frontpage-api     = { min = 5 }
    graphql-api       = { min = 5 }
    image-api         = { min = 6 }
    learningpath-api  = { min = 4 }
    ndla-frontend     = { min = 6, max = 30 }
    oembed-proxy      = { min = 4 }
    proxy             = { min = 6, max = 30 }
    search-api        = { min = 6 }
  }
}
