resource "aws_iam_role" "iam_for_lambda" {
  name               = "lambdaIAMRole-${var.env_name}.${var.name}"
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

resource "aws_lambda_function" "lambda_function" {
  filename         = var.filepath
  function_name    = "${var.env_name}-${var.name}"
  role             = aws_iam_role.iam_for_lambda.arn
  handler          = var.entry_point
  source_code_hash = filebase64sha256(var.filepath)
  runtime          = var.runtime
  memory_size      = var.memory_size
  timeout          = var.timeout

  environment {
    variables = var.environment_vars
  }
}
