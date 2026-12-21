locals {
  matomo_ai_chatbot_site_id = lookup({
    test    = 1
    staging = 2
    prod    = 3
  }, var.env_name, null)
  matomo_ai_chatbot_tracking_enabled = local.matomo_ai_chatbot_site_id != null
  matomo_ai_chatbot_lambda_name      = "MatomoAIChatbotTracking-${var.env_name}"

  ai_chatbot_user_agents = [
    "ChatGPT-User",
    "MistralAI-User",
    "Gemini-Deep-Research",
    "Claude-User",
    "Perplexity-User",
    "Google-NotebookLM",
    "Google-GeminiNotebook",
  ]
}

module "matomo_ai_chatbot_lambda" {
  source  = "terraform-aws-modules/lambda/aws"
  version = local.module_versions.lambda
  count   = local.matomo_ai_chatbot_tracking_enabled ? 1 : 0

  providers = {
    aws = aws.virginia
  }

  function_name = local.matomo_ai_chatbot_lambda_name
  description   = "Forwards AI chatbot requests from frontend CloudFront access logs to Matomo"
  handler       = "handler.lambda_handler"
  runtime       = "python3.13"
  timeout       = 60

  cloudwatch_logs_retention_in_days  = 365
  attach_create_log_group_permission = false

  create_async_event_config                 = true
  create_current_version_async_event_config = false
  maximum_retry_attempts                    = 2
  maximum_event_age_in_seconds              = 21600
  destination_on_failure                    = aws_sqs_queue.matomo_ai_chatbot_failed[0].arn
  attach_async_event_policy                 = true

  source_path = [{
    path     = "${path.module}/lambdas/matomo_ai_chatbot_tracking/"
    patterns = ["!(.*/)?\\..*"]
  }]
  trigger_on_package_timestamp = false

  tags = {
    Name = local.matomo_ai_chatbot_lambda_name
  }

  environment_variables = {
    MATOMO_URL          = "https://tall.ndla.no"
    MATOMO_SITE_ID      = tostring(local.matomo_ai_chatbot_site_id)
    SITE_BASE_URL       = "https://${local.frontend_base_domain}"
    USER_AGENT_PATTERNS = join(",", local.ai_chatbot_user_agents)
  }
}

resource "aws_sqs_queue" "matomo_ai_chatbot_failed" {
  provider = aws.virginia
  count    = local.matomo_ai_chatbot_tracking_enabled ? 1 : 0

  name                      = "${local.matomo_ai_chatbot_lambda_name}-failed"
  message_retention_seconds = 1209600
}

resource "aws_lambda_permission" "matomo_ai_chatbot_cloudwatch_logs" {
  provider = aws.virginia
  count    = local.matomo_ai_chatbot_tracking_enabled ? 1 : 0

  statement_id  = "AllowExecutionFromCloudWatchLogs"
  action        = "lambda:InvokeFunction"
  function_name = module.matomo_ai_chatbot_lambda[0].lambda_function_name
  principal     = "logs.amazonaws.com"
  source_arn    = "${module.frontend_cloudfront.access_log_group_arn}:*"
}

resource "aws_cloudwatch_log_subscription_filter" "matomo_ai_chatbot" {
  provider = aws.virginia
  count    = local.matomo_ai_chatbot_tracking_enabled ? 1 : 0

  name            = "matomo-ai-chatbot-tracking"
  log_group_name  = module.frontend_cloudfront.access_log_group_name
  filter_pattern  = join(" ", [for ua in local.ai_chatbot_user_agents : "?\"${ua}\""])
  destination_arn = module.matomo_ai_chatbot_lambda[0].lambda_function_arn

  depends_on = [aws_lambda_permission.matomo_ai_chatbot_cloudwatch_logs]
}
