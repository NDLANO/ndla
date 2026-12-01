variable "environment" {
  description = "Outputs from the environment's aws unit"
  type        = any
}

locals {
  environment = var.environment
}
