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
