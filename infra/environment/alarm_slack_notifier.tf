locals {
  lambda_name = "AlarmSlackNotifier-${var.env_name}"
}
module "cloudwatch_alert_lambda_function" {
  source  = "terraform-aws-modules/lambda/aws"
  version = local.module_versions.lambda

  function_name = local.lambda_name
  description   = "A function that relays cloudwatch alarms to a slack channel"
  handler       = "alarm_service.lambda_handler"
  runtime       = "python3.13"

  cloudwatch_logs_retention_in_days  = 365
  attach_create_log_group_permission = false

  source_path = [{
    path             = "${path.module}/lambdas/cloudwatch_alarm/"
    pip_requirements = true
    patterns         = ["!(.*/)?\\..*"]
  }]
  trigger_on_package_timestamp = false

  tags = {
    Name = local.lambda_name
  }

  environment_variables = {
    SLACK_TOKEN      = data.onepassword_item.grafana-slack-app-token.credential
    SLACK_CHANNEL    = var.env_name == "prod" ? "ndla-monitoring" : "ndla-monitoring-test"
    NDLA_ENVIRONMENT = var.env_name
  }
}

data "onepassword_item" "grafana-slack-app-token" {
  title = "knowit-slack-token"
  vault = data.onepassword_vault.ndla-vault.uuid
}

data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

resource "aws_sns_topic" "alert-topic" {
  name = "${var.env_name}-alerts"
}

resource "aws_sns_topic_policy" "alert_topic_policy" {
  arn    = aws_sns_topic.alert-topic.arn
  policy = data.aws_iam_policy_document.alert_topic_policy_document.json
}

data "aws_iam_policy_document" "alert_topic_policy_document" {
  policy_id = "__default_policy_ID"

  statement {
    sid = "__default_statement_ID"

    actions = [
      "SNS:Subscribe",
      "SNS:SetTopicAttributes",
      "SNS:RemovePermission",
      "SNS:Receive",
      "SNS:Publish",
      "SNS:ListSubscriptionsByTopic",
      "SNS:GetTopicAttributes",
      "SNS:DeleteTopic",
      "SNS:AddPermission",
    ]

    effect    = "Allow"
    resources = [aws_sns_topic.alert-topic.arn]

    principals {
      type        = "AWS"
      identifiers = ["*"]
    }

    condition {
      test     = "StringEquals"
      variable = "AWS:SourceOwner"

      values = [
        data.aws_caller_identity.current.account_id,
      ]
    }
  }

  // To allow cloudwatch events to publish to the SNS topic
  statement {
    sid       = "Allow CloudwatchEvents"
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.alert-topic.arn]

    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }
  }

  // To allow RDS to publish events to the SNS topic (special db events in addition to regular cloudwatch alarms)
  statement {
    sid       = "Allow RDS Event Notification"
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.alert-topic.arn]

    principals {
      type        = "Service"
      identifiers = ["rds.amazonaws.com"]
    }
  }
}

resource "aws_sns_topic_subscription" "autoscaling_lambda_function" {
  topic_arn = aws_sns_topic.alert-topic.arn
  protocol  = "lambda"
  endpoint  = module.cloudwatch_alert_lambda_function.lambda_function_arn
}

resource "aws_lambda_permission" "sns_autoscaling_permission" {
  statement_id  = "AllowExecutionFromSNS-${var.env_name}"
  action        = "lambda:InvokeFunction"
  function_name = module.cloudwatch_alert_lambda_function.lambda_function_arn
  principal     = "sns.amazonaws.com"
  source_arn    = aws_sns_topic.alert-topic.arn
}
