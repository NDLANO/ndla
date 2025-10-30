module "article-api-multi-elasticsearch" {
  count  = var.elasticsearch ? 1 : 0
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "article-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name

  eck_status = var.crd_applied
}

module "article-api-index-cronjob" {
  count             = local.aws_count
  source            = "./index_api"
  component_name    = "article-api"
  api_host_variable = "ARTICLE_API_HOST"
  repositories      = local.helm_repositories
}
