module "draft-api-postgres" {
  source = "./database"

  name     = "draft-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class            = lookup(var.db_components, "draft_api_instance_type", "db.t3.small")
  alarms_sns_topic_arn      = module.rds_cloudwatch_sns_alarm.sns_topic_arn
  freeable_memory_threshold = 40000000
  multi_az                  = var.env_name == "prod" ? true : false
}

