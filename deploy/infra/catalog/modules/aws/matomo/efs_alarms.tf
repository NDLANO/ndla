locals {
  alarm_prefix = "${var.env_name}-${aws_efs_file_system.matomo-efs.name}"
}

resource "aws_cloudwatch_metric_alarm" "cloudwatch_alarm" {
  alarm_name          = "${local.alarm_prefix}_above_100_percent_io_limit"
  alarm_description   = "This alarm helps in ensuring that the workload stays within the I/O limit available to the file system. If the metric reaches its I/O limit consistently, consider moving the application to a file system that uses Max I/O performance as mode. For troubleshooting, check clients that are connected to the file system and applications of the clients that throttles the file system."
  metric_name         = "PercentIOLimit"
  namespace           = "AWS/EFS"
  statistic           = "Average"
  period              = 600
  evaluation_periods  = 15
  datapoints_to_alarm = 15
  threshold           = 100
  comparison_operator = "GreaterThanOrEqualToThreshold"
  alarm_actions       = [var.alarms_sns_topic_arn]
  ok_actions          = [var.alarms_sns_topic_arn]
  dimensions = {
    FileSystemId = aws_efs_file_system.matomo-efs.id
  }
}
