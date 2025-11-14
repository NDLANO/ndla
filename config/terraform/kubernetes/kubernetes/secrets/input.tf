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

variable "onepassword_vault_uuid" {}
variable "env_name" {}

locals {
  lookup_env = var.env_name == "local" ? "test" : var.env_name
}
