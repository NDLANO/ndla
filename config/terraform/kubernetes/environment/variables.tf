variable "aws_region" {
  type = "string"
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  description = "The name to give the environment"
  type = "string"
}

variable "map_users" {
  description = "Additional IAM users to add to the aws-auth configmap."
  type        = "list"
}

variable "map_accounts" {
  description = "Additional AWS account numbers to add to the aws-auth configmap."
  type        = "list"
}

variable "region" {
  description = "The AWS region in which to create resources"
  type = "string"
  default = "eu-west-1"
}

variable "vpc_availabilitie_zones" {
  description = "Availability zones for the VPC"
  type = "list"
  default = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
}

variable "db_components" {
  type = "map"
  description = "A map containing overriding database settings for a specific component"
  default = {}
}

variable "domain_name" {
  type = "string"
  description = "Override the automatically created domain name for this environment"
  default = ""
}