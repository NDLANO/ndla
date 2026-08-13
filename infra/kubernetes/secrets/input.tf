terraform {
  required_providers {
    onepassword = {
      source = "1Password/onepassword"
    }
    kubernetes = {
      source = "hashicorp/kubernetes"
    }
    random = {
      source = "hashicorp/random"
    }
  }
}

variable "onepassword_vault_uuid" {
  type = string
}
variable "env_name" {
  type = string
}

variable "enable_edlib" {
  description = "Whether Edlib (Hub + Content Author) secrets should be created"
  type        = bool
  default     = false
}

variable "edlib_data" {
  description = "The `edlib-data` output from the environment remote state. May be null if not yet populated."
  type        = any
  default     = null
  sensitive   = true
}

locals {
  lookup_env = var.env_name == "local" ? "test" : var.env_name
}
