# General
variable "env_name" {}
variable "component_name" {}

# Autoscaling group
variable "autoscaling_group_instance_name" {}

# In lack of support for count on the module
variable "poor_mans_module_count" { default = 1 }

# Scaling definitions
variable "scaling_type" { default = "cpu" }

variable "scaling_values" {
  type = "map"
  default = {
    "cpu.metric_name" = "CPUUtilization"
    "cpu.statistic_to_use_high" = "Average"
    "cpu.statistic_to_use_low" = "Average"
    "cpu.high_threshold" = "60"
    "cpu.low_threshold" = "20"

    "network_in.metric_name" = "NetworkIn"
    "network_in.statistic_to_use_high" = "Maximum"
    "network_in.statistic_to_use_low" = "Average"
    "network_in.high_threshold" = "300000000"
    "network_in.low_threshold" = "30000000"

    "spillovercount.metric_name" = "SpilloverCount"
    "spillovercount.statistic_to_use_high" = "Sum"
    "spillovercount.statistic_to_use_low" = "Sum"
    "spillovercount.high_threshold" = "3"
    "spillovercount.low_threshold" = "0"

    "latency.metric_name" = "Latency"
    "latency.statistic_to_use_high" = "Average"
    "latency.statistic_to_use_low" = "Average"
    "latency.high_threshold" = "1"
    "latency.low_threshold" = "0.2"
  }
}
