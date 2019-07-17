module "autoscaling_slack_notifier" {
  source = "./lambda_function"

  name        = "AutoscalingSlackNotifier"
  env_name    = var.env_name
  description = "A function that relays autoscaling events to a slack channel"
  filepath    = "../scripts/autoscaling_lambda_function.zip"
  entry_point = "autoscaling_lambda_function.lambda_handler"
}

resource "aws_sns_topic" "autoscaling" {
  name = "${var.env_name}-autoscalingNotifications"
}

resource "aws_sns_topic_subscription" "autoscaling_lambda_function" {
  topic_arn = aws_sns_topic.autoscaling.arn
  protocol  = "lambda"
  endpoint  = module.autoscaling_slack_notifier.arn
}

resource "aws_lambda_permission" "sns_autoscaling_permission" {
  statement_id  = "AllowExecutionFromSNS"
  action        = "lambda:InvokeFunction"
  function_name = module.autoscaling_slack_notifier.arn
  principal     = "sns.amazonaws.com"
  source_arn    = aws_sns_topic.autoscaling.arn
}

