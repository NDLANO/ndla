variable "env_name" {}
variable "component_name" {}
variable "timestamp" {}
variable "postgres_username" { default = "data_master" }
variable "postgres_password" {} # Password for the master DB user TODO: This may show up in logs, and it will be stored in the state file

variable "vpc_id" {}
variable "subnets" {} # Comma-separated list of subnets

variable "source_security_group_id" {}

variable "route53_id" {}
variable "route53_zone_name" {}

variable "engine_version" { default = "9.5.10" }
variable "instance_class" { default = "db.t2.micro" }

variable "allocated_storage" { default = 8 } # Initially allocated storage size specified in GBs
variable "backup_retention_period" { default = 7 } # The number of days that automated backups are retained before deletion

variable "resource_count" { default = 1 }

variable "lambda_function_arn" {
  description = "The ARN of the lambda function which will subscribe to the sns topic"
  type = "string"
}
