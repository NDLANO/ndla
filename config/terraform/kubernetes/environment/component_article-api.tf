module "article-api-postgres" {
  source = "./database"

  name     = "article-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class = lookup(
    var.db_components,
    "article_api_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "article-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "article-api"
  subnet_id               = [module.vpc.private_subnets[0]]
  security_group_ids      = [module.eks.worker_security_group_id]
  aws_region              = local.aws_region
  instance_type           = lookup(var.elasticsearch_instance_types, "article-api", "t2.small.elasticsearch")
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "article-api-attachments-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "article-attachments.2.ndla"

  force_destroy = false

  cors_rules = [
    {
      allowed_methods = ["HEAD"]
      allowed_origins = ["*"]
      allowed_headers = []
    }
  ]
}

output "article-api-attachments-s3-bucket-name" {
  value = module.article-api-attachments-s3.bucket-name
}

module "article-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "article-api"
  api_host_variable = "ARTICLE_API_HOST"
  repositories      = local.helm_repositories
}