resource "aws_iam_role" "iam_for_lambda" {
  name = "lambdaIAMRole-${var.env_name}.${var.name}"
  assume_role_policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": "sts:AssumeRole",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Effect": "Allow",
      "Sid": ""
    }
  ]
}
EOF
}

resource "aws_iam_role_policy" "vpc_iam_for_lambda" {
  name = "lambdaVPCIAMRole-${var.env_name}.${var.name}"
  role = "${aws_iam_role.iam_for_lambda.id}"
  policy= <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Action": [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "ec2:CreateNetworkInterface",
          "ec2:DescribeNetworkInterfaces",
          "ec2:DeleteNetworkInterface"
        ],
        "Resource": "*"
      }
    ]
}
EOF
}

resource "aws_lambda_permission" "allow_cloudwatch" {
  statement_id   = "AllowExecutionFromCloudWatch-${var.env_name}-${var.name}"
  action         = "lambda:InvokeFunction"
  function_name  = "${aws_lambda_function.lambda_function.function_name}"
  principal      = "events.amazonaws.com"
  source_arn     = "${aws_cloudwatch_event_rule.event_rule.arn}"
}

resource "aws_lambda_function" "lambda_function" {
  filename = "${path.root}/${var.filepath}"
  function_name = "${var.env_name}-${var.name}"
  role = "${aws_iam_role.iam_for_lambda.arn}"
  handler = "${var.entry_point}"
  source_code_hash = "${base64sha256(file("${path.root}/${var.filepath}"))}"
  runtime = "${var.runtime}"
  timeout = "${var.timeout}"

  environment {
    variables = "${var.environemnt_vars}"
  }

  vpc_config {
    subnet_ids = ["${var.subnet_ids}"]
    security_group_ids = ["${var.security_group_ids}"]
  }
}

resource "aws_cloudwatch_event_rule" "event_rule" {
  name = "publishing-function-trigger"
  schedule_expression = "${var.schedule_expression}"
}

resource "aws_cloudwatch_event_target" "event_target" {
  rule = "${aws_cloudwatch_event_rule.event_rule.name}"
  arn = "${aws_lambda_function.lambda_function.arn}"
}
