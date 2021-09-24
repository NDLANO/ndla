variable "component_name" {
  description = "The name of the component"
  type        = string
}

variable "api_host_variable" {
  description = "The variable which contains the host name of the api"
  type        = string
}

variable "repositories" {
  description = "Helm repositories map"
}