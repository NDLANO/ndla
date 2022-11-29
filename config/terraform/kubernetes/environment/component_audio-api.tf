module "audio-api-postgres" {
  source = "./database"

  name     = "audio-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class       = lookup(var.db_components, "audio_api_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "audio-api-elasticsearch" {
  source = "./elasticsearch"

  env_name                = var.env_name
  component_name          = "audio-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
}

module "audio-api-multi-elasticsearch" {
  source = "./elasticsearch-multi"

  env_name                = var.env_name
  component_name          = "audio-api"
  elasticsearch_namespace = kubernetes_namespace.elasticsearch-ns.metadata.0.name
  helm_repo_name          = local.helm_repositories.elastic.url
  point_to_new            = var.new_elasticsearch
}

module "audio-api-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "audio.2.ndla"

  force_destroy = false
}

output "audio-api-s3-bucket-name" {
  value = module.audio-api-s3.bucket-name
}

module "audio-api-index-cronjob" {
  source            = "./index_api"
  component_name    = "audio-api"
  api_host_variable = "AUDIO_API_HOST"
  repositories      = local.helm_repositories
}

