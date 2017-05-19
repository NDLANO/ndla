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
    cpu.metric_name= "CPUUtilization"
    cpu.statistic_to_use_high =  "Average"
    cpu.statistic_to_use_low =  "Average"
    cpu.high_threshold = "60"
    cpu.low_threshold = "20"

    network_in.metric_name= "NetworkIn"
    network_in.statistic_to_use_high =  "Maximum"
    network_in.statistic_to_use_low =  "Average"
    network_in.high_threshold = "100000000"
    network_in.low_threshold = "30000000"
  }
}
