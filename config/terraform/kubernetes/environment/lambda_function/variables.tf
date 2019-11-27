variable "filepath" {}    # Path to a .zip file containing the source code
variable "name" {}        # A unique name for the lambda function
variable "env_name" {}    # Name of the environment
variable "entry_point" {} # The function entrypoint in your code
variable "runtime" { default = "python2.7" }
variable "description" { default = "Default lambda function description" }
variable "memory_size" { default = 128 } # Amount of memory in MB the function can use
variable "timeout" { default = 5 }       # Timeout in seconds
variable "environment_vars" {
  type = map(string)
  default = {
    DUMMY = "dummy" # https://github.com/hashicorp/terraform/issues/15651
  }
}
