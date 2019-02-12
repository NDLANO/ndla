module "cloudwatch_to_loggly" {
  source = "./lambda_function"

  name = "CloudWatchToLoggly"
  env_name = "${var.env_name}"
  description = "Sends cloud watch logs to loggly"
  filepath = "../../scripts/cloudwatch_logs_to_loggly.zip"
  entry_point = "cloudwatch_logs_to_loggly.handler"
  runtime = "nodejs8.10"

  environemnt_vars = {
    kmsEncryptedCustomerToken = "${data.aws_kms_ciphertext.loggly_customer_key.ciphertext_blob}"
    logglyHostName = "logs-01.loggly.com"
    logglyTags = "Cloudwatch2Loggly"
  }
}

resource "aws_kms_key" "loggly_customer_key" {
  description = "loggly customer key"
  is_enabled  = true
}

data "aws_kms_ciphertext" "loggly_customer_key" {
  key_id = "${aws_kms_key.loggly_customer_key.key_id}"
  plaintext = "***REMOVED***"
}

resource "aws_cloudwatch_log_group" "proxy_log_group" {
  name = "${replace(var.env_name, "_", "-")}-proxy"
}

resource "aws_lambda_permission" "cloudwatch_permission" {
  statement_id = "AllowCloudwatchSubFromLambda-${var.env_name}"
  action = "lambda:InvokeFunction"
  function_name = "${module.cloudwatch_to_loggly.arn}"
  principal = "logs.eu-west-1.amazonaws.com"
  source_arn = "${aws_cloudwatch_log_group.proxy_log_group.arn}"
}

resource "aws_cloudwatch_log_subscription_filter" "lambdafunction_subscription" {
  depends_on = ["aws_lambda_permission.cloudwatch_permission"]
  destination_arn = "${module.cloudwatch_to_loggly.arn}"
  filter_pattern = ""
  log_group_name = "${aws_cloudwatch_log_group.proxy_log_group.arn}"
  name = "proxy-log-subscription"
}

resource "aws_iam_policy" "cloudwatch_full_access" {
  name = "CloudWatch-Full-Access-${var.env_name}"
  description = "IAM policy for full access to cloudwatch"
  policy = <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Action": [
                "autoscaling:Describe*",
                "cloudwatch:*",
                "logs:*",
                "sns:*",
                "iam:GetPolicy",
                "iam:GetPolicyVersion",
                "iam:GetRole"
            ],
            "Effect": "Allow",
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": "iam:CreateServiceLinkedRole",
            "Resource": "arn:aws:iam::*:role/aws-service-role/events.amazonaws.com/AWSServiceRoleForCloudWatchEvents*",
            "Condition": {
                "StringLike": {
                    "iam:AWSServiceName": "events.amazonaws.com"
                }
            }
        }
    ]
}
EOF
}

resource "aws_iam_role_policy_attachment" "lambda_cloudwatch_full_access" {
  role = "${module.cloudwatch_to_loggly.iam_role_name}"
  policy_arn = "${aws_iam_policy.cloudwatch_full_access.arn}"
}