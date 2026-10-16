module "taxonomy-api-postgres" {
  source = "./database"

  name     = "taxonomy-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "taxonomy_api_instance_type", "db.t4g.medium")
  storage_size         = 100
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false
}
