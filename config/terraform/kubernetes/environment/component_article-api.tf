module "article-api-postgres" {
  source = "./database"

  name     = "article-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class = lookup(
    var.db_components,
    "article_api_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn      = module.rds_cloudwatch_sns_alarm.sns_topic_arn
  freeable_memory_threshold = 40000000
  multi_az                  = var.env_name == "prod" ? true : false
}

module "article-api-attachments-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "article-attachments.2.ndla"

  force_destroy = false

  cors_rules = [
    {
      cors_name       = "allow_head"
      allowed_methods = ["HEAD"]
      allowed_origins = ["*"]
      allowed_headers = []
    }
  ]
}

output "article-api-attachments-s3-bucket-name" {
  value = module.article-api-attachments-s3.bucket-name
}
