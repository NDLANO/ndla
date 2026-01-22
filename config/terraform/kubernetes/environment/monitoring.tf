locals {
  monitoring_zone = "eu-west-1a"
}
resource "aws_ebs_volume" "grafana_volume" {
  availability_zone = local.monitoring_zone
  size              = 20
  type              = "gp3"
  tags = {
    Name = "grafana-volume"
  }
}
resource "aws_ebs_volume" "prometheus_volume" {
  availability_zone = local.monitoring_zone
  size              = 200
  type              = "gp3"
  tags = {
    Name = "grafana-volume"
  }
}
output "grafana_volume_id" {
  value = aws_ebs_volume.grafana_volume.id
}

output "grafana_volume_availability_zone" {
  value = aws_ebs_volume.grafana_volume.availability_zone
}

output "prometheus_volume_id" {
  value = aws_ebs_volume.prometheus_volume.id
}

output "prometheus_volume_availability_zone" {
  value = aws_ebs_volume.prometheus_volume.availability_zone
}

module "grafana_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                 = "grafana"
  attach_custom_policy = true

  // Source: https://github.com/grafana/grafana/blob/f4305f5aebadea04626f4934ef746ec9e59260be/docs/sources/datasources/aws-cloudwatch/configure/index.md
  policy_statements = [
    {
      sid    = "AllowReadingMetricsFromCloudWatch"
      effect = "Allow"
      actions = [
        "CloudWatch:DescribeAlarmsForMetric",
        "CloudWatch:DescribeAlarmHistory",
        "CloudWatch:DescribeAlarms",
        "CloudWatch:ListMetrics",
        "CloudWatch:GetMetricData",
        "CloudWatch:GetInsightRuleReport"
      ]
      resources = ["*"]
    },
    {
      sid       = "AllowReadingResourceMetricsFromPerformanceInsights"
      effect    = "Allow"
      actions   = ["pi:GetResourceMetrics"]
      resources = ["*"]
    },
    {
      sid    = "AllowReadingLogsFromCloudWatch"
      effect = "Allow"
      actions = [
        "logs:DescribeLogGroups",
        "logs:GetLogGroupFields",
        "logs:StartQuery",
        "logs:StopQuery",
        "logs:GetQueryResults",
        "logs:GetLogEvents"
      ]
      resources = ["*"]
    },
    {
      sid       = "AllowReadingTagsInstancesRegionsFromEC2"
      effect    = "Allow"
      actions   = ["ec2:DescribeTags", "ec2:DescribeInstances", "ec2:DescribeRegions"]
      resources = ["*"]
    },
    {
      sid       = "AllowReadingResourcesForTags"
      effect    = "Allow"
      actions   = ["tag:GetResources"]
      resources = ["*"]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "monitoring"
      service_account = "grafana"
    }
  }
}
