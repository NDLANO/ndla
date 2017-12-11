module "publish_articles_function" {
  source = "./lambda_function"

  name = "SlackCodeDeployNotifier"
  env_name = "${var.env_name}"
  description = "Publishes articles and sends a report to slack"
  filepath = "scripts/publish_articles.zip"
  entry_point = "publish_articles.lambda_handler"
}

