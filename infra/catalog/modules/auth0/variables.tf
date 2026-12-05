variable "env_name" {
  description = "Environment name, e.g. test, staging, prod"
}

variable "auth0_domain" {
  type = string
}

variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting"
}

variable "account_id" {
  type        = string
  description = "The AWS account the environment lives in"
}

variable "dns_root_domain" {
  type        = string
  description = "Domain of the environment's Route53 zone, created by the dns unit"
}
