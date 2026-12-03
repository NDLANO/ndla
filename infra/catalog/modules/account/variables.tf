variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "account_id" {
  type        = string
  description = "The AWS account the environment lives in"
}

variable "account_alias" {
  type        = string
  description = "The alias of the AWS account, used in its sign-in URL"
}
