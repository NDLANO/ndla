# Scaling policies
resource "aws_autoscaling_policy" "capacity_up1" {
  count = "${var.poor_mans_module_count}"
  name                   = "${var.env_name}.${var.component_name}.capacity_up1"
  scaling_adjustment     = 1
  adjustment_type        = "ChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${var.autoscaling_group_instance_name}"
}

resource "aws_autoscaling_policy" "capacity_up_double" {
  count = "${var.poor_mans_module_count}"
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

resource "aws_cloudwatch_metric_alarm" "high_alarm" {
  count = "${var.poor_mans_module_count}"
  alarm_name          = "${var.env_name}.${var.component_name}.high_alarm(${var.scaling_type})"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "3"
  metric_name         = "${lookup(var.scaling_values, "${var.scaling_type}.metric_name")}"
  namespace           = "AWS/ELB"
  period              = "60" # Has to be at least the same period as monitoring in order to get correct results. Currently 60s for elb metrics.
  statistic           = "${lookup(var.scaling_values, "${var.scaling_type}.statistic_to_use_high")}"
  threshold           = "${lookup(var.scaling_values, "${var.scaling_type}.high_threshold")}"

  dimensions = {
    LoadBalancerName = "${var.load_balancer_name}"
  }
  treat_missing_data = "${var.treat_missing_data}"
  alarm_description = "${var.env_name}.${var.component_name}.high_alarm(${var.scaling_type})"
  alarm_actions     = ["${var.scaling_type == "cpu" ? aws_autoscaling_policy.capacity_up_double[count.index].arn : aws_autoscaling_policy.capacity_up1[count.index].arn}"]
}

resource "aws_cloudwatch_metric_alarm" "low_alarm" {
  count = "${var.poor_mans_module_count}"
  alarm_name          = "${var.env_name}.${var.component_name}.low_alarm(${var.scaling_type})"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "3"
  metric_name         = "${lookup(var.scaling_values, "${var.scaling_type}.metric_name")}"
  namespace           = "AWS/ELB"
  period              = "60" # Has to be at least the same period as monitoring in order to get correct results. Currently 60s for elb metrics.
  statistic           = "${lookup(var.scaling_values, "${var.scaling_type}.statistic_to_use_low")}"
  threshold           = "${lookup(var.scaling_values, "${var.scaling_type}.low_threshold")}"

  dimensions = {
    LoadBalancerName = "${var.load_balancer_name}"
  }

  treat_missing_data = "${var.treat_missing_data}"
  alarm_description = "${var.env_name}.${var.component_name}.low_alarm(${var.scaling_type})"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_down1[count.index].arn}"]
}