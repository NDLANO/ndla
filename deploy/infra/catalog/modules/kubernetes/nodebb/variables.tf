variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "onepassword_vault_uuid" {
  type = string
}

variable "environment" {
  type = any
}
