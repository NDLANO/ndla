module "codedeploy_slack_notifier" {
  source = "./lambda_function"

  name = "SlackCodeDeployNotifier"
  env_name = "${var.env_name}"
  description = "Sends deployment information to slack"
  filepath = "scripts/codedeploy_lambda_function.zip"
  entry_point = "codedeploy_lambda_function.lambda_handler"
}

resource "aws_sns_topic" "codedeploy_messages" {
  name = "${var.env_name}-deployments"
}

resource "aws_sns_topic_subscription" "lambda_function_subscription" {
  topic_arn = "${aws_sns_topic.codedeploy_messages.arn}"
  protocol = "lambda"
  endpoint = "${module.codedeploy_slack_notifier.arn}"
}

resource "aws_lambda_permission" "sns_codedeploy_permission" {
  statement_id = "AllowExecutionFromSNS"
  action = "lambda:InvokeFunction"
  function_name = "${module.codedeploy_slack_notifier.arn}"
  principal = "sns.amazonaws.com"
  source_arn = "${aws_sns_topic.codedeploy_messages.arn}"
}

resource "aws_iam_role_policy_attachment" "codedeploy_slack_s3_ro_attachment" {
  role       = "${module.codedeploy_slack_notifier.iam_role_name}"
  policy_arn = "${aws_iam_policy.s3_read_only.arn}"
}

resource "aws_iam_role_policy_attachment" "codedeploy_slack_codedeploy_attachment" {
  role       = "${module.codedeploy_slack_notifier.iam_role_name}"
  policy_arn = "${aws_iam_policy.codedeploy_read_only.arn}"
}
