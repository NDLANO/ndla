# General
variable "env_name" {}
variable "component_name" {}

# Autoscaling group
variable "autoscaling_group_instance_name" {}

variable "load_balancer_name" {}

# In lack of support for count on the module
variable "poor_mans_module_count" { default = 1 }

# Scaling definitions
variable "scaling_type" { default = "latency" }

variable "treat_missing_data" { default = "notBreaching" }

variable "scaling_values" {
  type = "map"
  default = {
    "latency.metric_name" = "Latency"
    "latency.statistic_to_use_high" =  "Average"
    "latency.statistic_to_use_low" =  "Average"
    "latency.high_threshold" = "1"
    "latency.low_threshold" = "0.200"
  }
}
