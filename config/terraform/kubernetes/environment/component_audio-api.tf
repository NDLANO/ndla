module "audio-api-postgres" {
  source = "./database"

  name     = "audio-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  #security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "audio_api_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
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


