module "draft-api-multi-elasticsearch" {
  count  = var.elasticsearch ? 1 : 0
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "draft-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name

  eck_status = var.crd_applied
}

module "draft-api-index-cronjob" {
  count             = local.aws_count
  source            = "./index_api"
  component_name    = "draft-api"
  api_host_variable = "DRAFT_API_HOST"
  repositories      = local.helm_repositories
}
