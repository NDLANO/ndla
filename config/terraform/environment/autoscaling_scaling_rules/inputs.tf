# General
variable "env_name" {}
variable "component_name" {}

# Autoscaling group
variable "autoscaling_group_instance_name" {}

# In lack of support for count on the module
variable "poor_mans_module_count" { default = 1 }
