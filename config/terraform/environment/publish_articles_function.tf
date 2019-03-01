module "publish_articles_function" {
  source = "./scheduled_lambda_function"

  name = "ArticlePublishFunction"
  env_name = "${var.env_name}"
  description = "Publishes articles and sends a report to slack"
  filepath = "../scripts/publish_articles.zip"
  entry_point = "publish_articles.lambda_handler"
  timeout = 300
  environment_vars = {
    KNOWIT_SLACK_TOKEN = "***REMOVED***",
    NDLA_SLACK_TOKEN = "***REMOVED***",
    NDLA_CLIENT_ID = "${var.env_name == "prod" ? "***REMOVED***" : var.env_name == "staging" ? "***REMOVED***" : "***REMOVED***"}",
    NDLA_CLIENT_SECRET = "${var.env_name == "prod" ? "***REMOVED***" : var.env_name == "staging" ? "***REMOVED***" : "***REMOVED***"}",
    NDLA_ENVIRONMENT = "${var.env_name}",
  }
  subnet_ids = ["${aws_subnet.private_a.id}", "${aws_subnet.private_b.id}"]
  security_group_ids = ["${module.draft-api-component.instance_security_group_id}"]

  schedule_expression = "cron(00 06 ? * * *)" // 06:00 on every day every month every year
}
