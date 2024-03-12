module "database_alarm_slack_notifier" {
  source = "./lambda_function"

  name        = "DatabaseAlarmSlackNotifier-k8s"
  env_name    = var.env_name
  description = "A function that relays RDS cloudwatch alarms to a slack channel"
  filepath    = "../../../scripts/cloudwatch_rds_alarm.zip"
  entry_point = "rds_alarm_service.lambda_handler"
  runtime     = "python3.10"

  environment_vars = {
    SLACK_TOKEN      = replace(trimspace(file("${path.module}/knowit-slack-token.txt")), "\n", "")
    NDLA_ENVIRONMENT = var.env_name
  }
}

module "rds_cloudwatch_sns_alarm" {
  source              = "./rds_cloudwatch_sns_alarm"
  env_name            = var.env_name
  lambda_function_arn = module.database_alarm_slack_notifier.arn
  db_instance_ids = concat([
    module.api-gateway-postgres.db_instance_id,
    module.article-api-postgres.db_instance_id,
    module.audio-api-postgres.db_instance_id,
    module.concept-api-postgres.db_instance_id,
    module.draft-api-postgres.db_instance_id,
    module.frontpage-api-postgres.db_instance_id,
    module.image-api-postgres.db_instance_id,
    module.learningpath-api-postgres.db_instance_id,
    module.taxonomy-api-postgres.db_instance_id,
    module.myndla-api-postgres.db_instance_id,
    ],
    module.matomo[*].db_instance_id
  )
}

