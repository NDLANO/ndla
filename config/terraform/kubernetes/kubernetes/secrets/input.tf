terraform {
  required_providers {
    onepassword = {
      source = "1Password/onepassword"
    }
    kubernetes = {
      source = "hashicorp/kubernetes"
    }
  }
}

variable "onepassword_vault_uuid" {
  type = string
}
variable "env_name" {
  type = string
}

locals {
  lookup_env = var.env_name == "local" ? "test" : var.env_name
}
