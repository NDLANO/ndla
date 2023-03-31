variable "env_name" { type = string }
variable "enabled" { description = "Whether to deploy linkerd installation" }
variable "repositories" {
  description = "Helm repositories map"
}