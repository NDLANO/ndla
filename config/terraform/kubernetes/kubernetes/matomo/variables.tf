variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "repositories" {
  description = "Helm repositories map"
}

variable "onepassword_vault_uuid" {
  type = string
}
