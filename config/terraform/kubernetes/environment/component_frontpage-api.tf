module "frontpage-api-postgres" {
  source = "./database"

  name     = "frontpage-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [module.eks.worker_security_group_id, aws_security_group.worker_group_sg.id]
  #security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class = lookup(
    var.db_components,
    "frontpage_api_instance_type",
    "db.t3.micro",
  )
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

