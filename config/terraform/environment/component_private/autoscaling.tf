
resource "aws_autoscaling_group" "instance" {
  count = "${var.poor_mans_module_count}"
  name                      = "${var.env_name}-${var.component_name}"
  launch_configuration      = "${aws_launch_configuration.instance.name}"

  lifecycle {
    create_before_destroy = true
  }

  max_size                  = "${var.autoscaling_max_size}"
  min_size                  = "${var.autoscaling_min_size}"
  health_check_grace_period = "${var.autoscaling_grace_period}"
  health_check_type         = "${var.autoscaling_health_check_function}"
  load_balancers            = [ "${aws_elb.instance.name}" ]
  vpc_zone_identifier       = [ "${split(",", var.private_subnets)}" ]

  tag {
    key                 = "Customer"
    value               = "NDLA"
    propagate_at_launch = true
  }

  tag {
    key                 = "Environment"
    value               = "${var.env_name}"
    propagate_at_launch = true
  }

  tag {
    key                 = "Name"
    value               = "${var.env_name}.${var.component_name}.ndla"
    propagate_at_launch = true
  }

}

resource "aws_autoscaling_notification" "slack_autoscaling_notifier" {
  count = "${var.poor_mans_module_count}"
  group_names   = [ "${aws_autoscaling_group.instance.name}" ]

  notifications = [
    "autoscaling:EC2_INSTANCE_LAUNCH",
    "autoscaling:EC2_INSTANCE_TERMINATE",
    "autoscaling:EC2_INSTANCE_LAUNCH_ERROR",
    "autoscaling:EC2_INSTANCE_TERMINATE_ERROR",
    "autoscaling:TEST_NOTIFICATION" ]

  topic_arn     = "${var.autoscaling_notification_arn}"
}

# Scaling policies
resource "aws_autoscaling_policy" "capacity_up1" {
  count = "${var.poor_mans_module_count}"
  name                   = "${var.env_name}.${var.component_name}.capacity_up1"
  scaling_adjustment     = 1
  adjustment_type        = "ChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${aws_autoscaling_group.instance.name}"
}

resource "aws_autoscaling_policy" "capacity_down1" {
  count = "${var.poor_mans_module_count}"
  name                   = "${var.env_name}.${var.component_name}.capacity_down1"
  scaling_adjustment     = -1
  adjustment_type        = "ChangeInCapacity"
  cooldown               = 300
  autoscaling_group_name = "${aws_autoscaling_group.instance.name}"
}

resource "aws_cloudwatch_metric_alarm" "cpu_high_alarm" {
  count = "${var.poor_mans_module_count}"
  alarm_name          = "${var.env_name}.${var.component_name}.cpu_high_alarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "60"

  dimensions {
    AutoScalingGroupName = "${aws_autoscaling_group.instance.name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.cpu_high_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_up1.arn}"]
}

resource "aws_cloudwatch_metric_alarm" "cpu_low_alarm" {
  count = "${var.poor_mans_module_count}"
  alarm_name          = "${var.env_name}.${var.component_name}.cpu_low_alarm"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "20"

  dimensions {
    AutoScalingGroupName = "${aws_autoscaling_group.instance.name}"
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
  statistic           = "Average"
  threshold           = "100000000"

  dimensions {
    AutoScalingGroupName = "${aws_autoscaling_group.instance.name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.network_in_high_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_up1.arn}"]
}

resource "aws_cloudwatch_metric_alarm" "network_in_low_alarm" {
  count = "${var.poor_mans_module_count && (var.component_name == "proxy" || var.component_name == "api-gateway") ? 1 : 0}"
  alarm_name          = "${var.env_name}.${var.component_name}.network_in_low_alarm"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "NetworkIn"
  namespace           = "AWS/EC2"
  period              = "300" # Has to be at least the same period as monitoring in order to get correct results. Currently 300s
  statistic           = "Average"
  threshold           = "30000000"

  dimensions {
    AutoScalingGroupName = "${aws_autoscaling_group.instance.name}"
  }

  alarm_description = "${var.env_name}.${var.component_name}.network_in_low_alarm"
  alarm_actions     = ["${aws_autoscaling_policy.capacity_down1.arn}"]
}
