data "terraform_remote_state" "environment" {
  count   = var.aws_count
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-environment.tfstate"
    region = "eu-central-1"
  }
}

variable "fallback-environment" {
  description = "Fallback environment to use when remote main state does not exists (local state)"
  default     = {}
  type        = any
}

variable "onepassword_vault_uuid" {
  type = string
}

locals {
  environment = try(data.terraform_remote_state.environment[0].outputs.all, var.fallback-environment)
}
