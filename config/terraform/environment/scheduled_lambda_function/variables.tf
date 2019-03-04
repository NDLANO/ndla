variable "filepath" {} # Path to a .zip file containing the source code
variable "name" {} # A unique name for the lambda function
variable "env_name"{} # Name of the environment
variable "entry_point" {} # The function entrypoint in your code
variable "schedule_expression" {} # How often the lambda function shuld be scheduled to run. https://docs.aws.amazon.com/AmazonCloudWatch/latest/events/ScheduledEvents.html
variable "runtime" { default = "python2.7" }
variable "description" { default = "Default lambda function description" }
variable "memory_size" { default = 128 } # Amount of memory in MB the function can use
variable "timeout" { default = 5 } # Timeout in seconds
variable "environment_vars" {
  type = "map"
  default = {}
}
variable "subnet_ids" {
  type = "list"
  default = []
}
variable "security_group_ids" {
  type = "list"
  default = []
}
