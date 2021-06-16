module "taxonomy-api-postgres" {
  source = "./database"

  name     = "taxonomy-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class       = lookup(var.db_components, "taxonomy_api_instance_type", "db.t3.small")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}

module "taxonomy-metadata-postgres" {
  source = "./database"

  name     = "taxonomy-metadata"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = module.eks.worker_security_group_id

  instance_class       = lookup(var.db_components, "taxonomy_metadata_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = module.rds_cloudwatch_sns_alarm.sns_topic_arn
}
