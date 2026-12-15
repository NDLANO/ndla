variable "environment" {
  description = "Outputs from the environment's main unit"
  type        = any
}

locals {
  environment = var.environment
}
