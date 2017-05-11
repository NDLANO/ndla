# Scaling policies
resource "aws_autoscaling_policy" "capacity_up1" {
  count = "${var.poor_mans_module_count && (var.component_name == "proxy" || var.component_name == "api-gateway") ? 1 : 0}"
  name                   = "${var.env_name}.${var.component_name}.capacity_up1"
  scaling_adjustment     = 1
  adjustment_type        = "ChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${var.autoscaling_group_instance_name}"
}

resource "aws_autoscaling_policy" "capacity_up_double" {
  count = "${var.poor_mans_module_count && (var.component_name != "proxy" && var.component_name != "api-gateway") ? 1 : 0}"
  name                   = "${var.env_name}.${var.component_name}.capacity_up_double"
  scaling_adjustment     = 100
  adjustment_type        = "PercentChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${var.autoscaling_group_instance_name}"
}

resource "aws_autoscaling_policy" "capacity_down1" {
  count = "${var.poor_mans_module_count}"
  name                   = "${var.env_name}.${var.component_name}.capacity_down1"
  scaling_adjustment     = -1
  adjustment_type        = "ChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${var.autoscaling_group_instance_name}"
}

resource "aws_cloudwatch_metric_alarm" "cpu_high_alarm" {
  count = "${var.poor_mans_module_count && (var.component_name != "proxy" && var.component_name != "api-gateway") ? 1 : 0}"
  alarm_name          = "${var.env_name}.${var.component_name}.cpu_high_alarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "60"

  dimensions {
    AutoScalingGroupName = "${var.autoscaling_group_instance_name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.cpu_high_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_up_double.arn}"]
}

resource "aws_cloudwatch_metric_alarm" "cpu_low_alarm" {
  count = "${var.poor_mans_module_count && (var.component_name != "proxy" && var.component_name != "api-gateway") ? 1 : 0}"
  alarm_name          = "${var.env_name}.${var.component_name}.cpu_low_alarm"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "3"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "20"

  dimensions {
    AutoScalingGroupName = "${var.autoscaling_group_instance_name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.cpu_low_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_down1.arn}"]
}

# Network policies for proxy components (aka. bottlenecks)
resource "aws_cloudwatch_metric_alarm" "network_in_high_alarm" {
  count = "${var.poor_mans_module_count && (var.component_name == "proxy" || var.component_name == "api-gateway") ? 1 : 0}"
  alarm_name          = "${var.env_name}.${var.component_name}.network_in_high_alarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "NetworkIn"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Maximum"
  threshold           = "100000000"

  dimensions {
    AutoScalingGroupName = "${var.autoscaling_group_instance_name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.network_in_high_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_up1.arn}"]
}

resource "aws_cloudwatch_metric_alarm" "network_in_low_alarm" {
  count = "${var.poor_mans_module_count && (var.component_name == "proxy" || var.component_name == "api-gateway") ? 1 : 0}"
  alarm_name          = "${var.env_name}.${var.component_name}.network_in_low_alarm"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "3"
  metric_name         = "NetworkIn"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "30000000"

  dimensions {
    AutoScalingGroupName = "${var.autoscaling_group_instance_name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.network_in_low_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_down1.arn}"]
}
