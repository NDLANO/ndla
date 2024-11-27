resource "aws_iam_policy" "k8s_worker_policy" {
  name   = "k8s-worker-permissions-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": [
        "s3:Get*",
        "s3:List*",
        "s3:Put*",
        "s3:DeleteObject*",
        "cloudwatch:Put*",
        "cloudwatch:List*",
        "logs:*",
        "cloudwatch:DescribeAlarms",
        "autoscaling:DescribeAutoScalingGroups",
        "autoscaling:DescribeAutoScalingInstances",
        "autoscaling:DescribeLaunchConfigurations",
        "autoscaling:DescribeTags",
        "autoscaling:SetDesiredCapacity",
        "autoscaling:TerminateInstanceInAutoScalingGroup",
        "ec2:*",
        "route53:GetChange",
        "route53:ChangeResourceRecordSets",
        "route53:ListHostedZonesByName"
      ],
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
POLICY

}

// Grafana
resource "aws_iam_policy" "grafana-policy" {
  name = "grafana-permissions-${var.env_name}"

  // Policy from here: https://grafana.com/docs/grafana/latest/datasources/aws-cloudwatch/
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowReadingMetricsFromCloudWatch",
      "Effect": "Allow",
      "Action": [
        "cloudwatch:DescribeAlarmsForMetric",
        "cloudwatch:DescribeAlarmHistory",
        "cloudwatch:DescribeAlarms",
        "cloudwatch:ListMetrics",
        "cloudwatch:GetMetricData",
        "cloudwatch:GetInsightRuleReport"
      ],
      "Resource": "*"
    },
    {
      "Sid": "AllowReadingLogsFromCloudWatch",
      "Effect": "Allow",
      "Action": [
        "logs:DescribeLogGroups",
        "logs:GetLogGroupFields",
        "logs:StartQuery",
        "logs:StopQuery",
        "logs:GetQueryResults",
        "logs:GetLogEvents"
      ],
      "Resource": "*"
    },
    {
      "Sid": "AllowReadingTagsInstancesRegionsFromEC2",
      "Effect": "Allow",
      "Action": ["ec2:DescribeTags", "ec2:DescribeInstances", "ec2:DescribeRegions"],
      "Resource": "*"
    },
    {
      "Sid": "AllowReadingResourcesForTags",
      "Effect": "Allow",
      "Action": "tag:GetResources",
      "Resource": "*"
    }
  ]
}
POLICY

}

resource "aws_iam_user" "grafana-user" {
  name = "grafana-${var.env_name}"
}

resource "aws_iam_user_policy_attachment" "grafana-attach" {
  user       = aws_iam_user.grafana-user.name
  policy_arn = aws_iam_policy.grafana-policy.arn
}

resource "aws_iam_access_key" "grafana-credentials" {
  user = aws_iam_user.grafana-user.name
}

output "grafana-user" {
  value = {
    name              = aws_iam_user.grafana-user.name
    access_key_id     = aws_iam_access_key.grafana-credentials.id
    access_key_secret = aws_iam_access_key.grafana-credentials.secret
  }
}

// Bedrock
resource "aws_iam_policy" "bedrock-policy" {
  name = "bedrock-permissions-${var.env_name}"

  policy = <<POLICY
  {
      "Version": "2012-10-17",
      "Statement": [
          {
              "Sid": "ProvisionedThroughputModelInvocation",
              "Effect": "Allow",
              "Action": [
                  "bedrock:InvokeModel",
                  "bedrock:InvokeModelWithResponseStream"
              ],
              "Resource": "arn:aws:bedrock:eu-central-1::foundation-model/anthropic.claude-3-haiku-20240307-v1:0"
          }
      ]
  }
POLICY

}

resource "aws_iam_user" "bedrock-user" {
  name = "bedrock-${var.env_name}"
}

resource "aws_iam_user_policy_attachment" "bedrock-attach" {
  user       = aws_iam_user.bedrock-user.name
  policy_arn = aws_iam_policy.bedrock-policy.arn
}

resource "aws_iam_access_key" "bedrock-credentials" {
  user = aws_iam_user.bedrock-user.name
}

output "bedrock-user" {
  value = {
    name              = aws_iam_user.bedrock-user.name
    access_key_id     = aws_iam_access_key.bedrock-credentials.id
    access_key_secret = aws_iam_access_key.bedrock-credentials.secret
  }
}

resource "aws_iam_policy" "transcribe-policy" {
  name = "transcribe-permissions-${var.env_name}"

  policy = <<POLICY
  {
      "Version": "2012-10-17",
      "Statement": [
          {
              "Sid": "AllowTranscribe",
              "Effect": "Allow",
              "Action": [
                  "transcribe:StartTranscriptionJob",
                  "transcribe:GetTranscriptionJob",
                  "transcribe:ListTranscriptionJobs"
              ],
              "Resource": "*"
          }
      ]
  }
POLICY

}

resource "aws_iam_user" "transcribe-user" {
  name = "transcribe-${var.env_name}"
}

resource "aws_iam_user_policy_attachment" "transcribe-attach" {
  user       = aws_iam_user.transcribe-user.name
  policy_arn = aws_iam_policy.transcribe-policy.arn
}

resource "aws_iam_access_key" "transcribe-credentials" {
  user = aws_iam_user.transcribe-user.name
}

output "transcribe-user" {
  value = {
    name              = aws_iam_user.transcribe-user.name
    access_key_id     = aws_iam_access_key.transcribe-credentials.id
    access_key_secret = aws_iam_access_key.transcribe-credentials.secret
  }
}