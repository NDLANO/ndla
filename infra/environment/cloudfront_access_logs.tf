locals {
  cloudfront_access_log_retention_in_days = 90

  // Available fields: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/standard-logs-reference.html
  // CloudFront incurs charges for log delivery of over 750 bytes (per request), so keep that in mind when adding fields.
  cloudfront_access_log_fields = [
    "x-edge-request-id",
    "c-ip",
    "c-country",
    "cs-method",
    "cs(Host)",
    "cs-uri-stem",
    "cs-uri-query",
    "cs-protocol-version",
    "cs(Referer)",
    "cs(User-Agent)",
    "cs-bytes",
    "sc-status",
    "sc-bytes",
    "time-taken",
    "time-to-first-byte",
    "origin-fbl",
    "x-edge-location",
    "x-edge-detailed-result-type",
  ]
}

// Without this AWS creates a policy per log group when the delivery is created, which
// eventually runs into the resource policy size limit. A single wildcard policy on the
// /aws/vendedlogs/ prefix covers every current and future log delivery instead.
data "aws_iam_policy_document" "cloudfront_vended_logs" {
  statement {
    sid    = "AWSLogDeliveryWrite20150319"
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["delivery.logs.amazonaws.com"]
    }

    actions = ["logs:CreateLogStream", "logs:PutLogEvents"]

    resources = [
      "arn:aws:logs:us-east-1:${data.aws_caller_identity.current.account_id}:log-group:/aws/vendedlogs/*",
      "arn:aws:logs:us-east-1:${data.aws_caller_identity.current.account_id}:log-group:/aws/vendedlogs/*:log-stream:*",
    ]

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }

    condition {
      test     = "ArnLike"
      variable = "aws:SourceArn"
      values   = ["arn:aws:logs:us-east-1:${data.aws_caller_identity.current.account_id}:*"]
    }
  }
}

resource "aws_cloudwatch_log_resource_policy" "cloudfront_vended_logs" {
  provider = aws.virginia

  policy_name     = "${var.env_name}-cloudfront-vended-logs"
  policy_document = data.aws_iam_policy_document.cloudfront_vended_logs.json
}
