module "database_alarm_slack_notifier" {
  source = "./lambda_function"

  name = "DatabaseAlarmSlackNotifier"
  env_name = "${var.env_name}"
  description = "A function that relays RDS cloudwatch alarms to a slack channel"
  filepath = "scripts/cloudwatch_rds_alarm.zip"
  entry_point = "rds_alarm_service.lambda_handler"

  environemnt_vars = {
    SLACK_TOKEN = "***REMOVED***"
    NDLA_CLIENT_ID = "BUlxQLaHBHf074D7eIIZuKar2fr54BPh"
    NDLA_CLIENT_SECRET = "***REMOVED***"
    NDLA_ENVIRONMENT = "${var.env_name}"
  }
}

module "rds_cloudwatch_sns_alarm" {
  source = "./rds_cloudwatch_sns_alarm"
  env_name = "${var.env_name}"
  lambda_function_arn = "${module.database_alarm_slack_notifier.arn}"
  db_instance_ids = [
    "${module.api-gateway-postgres.db_instance_id}",
    "${module.article-api-postgres.db_instance_id}",
    "${module.audio-api-postgres.db_instance_id}",
    "${module.draft-api-postgres.db_instance_id}",
    "${module.frontpage-api-postgres.db_instance_id}",
    "${module.image-api-postgres.db_instance_id}",
    "${module.learningpath-api-postgres.db_instance_id}",
    "${module.listing-api-postgres.db_instance_id}",
  ]
}
