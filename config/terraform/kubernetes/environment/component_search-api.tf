module "search-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "search-api"
  subnet_id               = [module.vpc.private_subnets[0]]
  security_group_ids      = [module.eks.worker_security_group_id]
  aws_region              = local.aws_region
  instance_type           = lookup(var.elasticsearch_instance_types, "search-api", "t2.small.elasticsearch")
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = data.helm_repository.elastic.metadata.0.name
  keep_old_elasticsearch  = var.keep_old_elasticsearch
}

