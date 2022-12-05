module "image-api-postgres" {
  source = "./database"

  name     = "image-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class       = lookup(var.db_components, "image_api_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "image-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "image-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "image-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "image-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch
}

module "image-api-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "images.2.ndla"

  force_destroy = false
}

output "image-api-s3-bucket-name" {
  value = module.image-api-s3.bucket-name
}

module "image-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "image-api"
  api_host_variable = "IMAGE_API_HOST"
  repositories      = local.helm_repositories
}
