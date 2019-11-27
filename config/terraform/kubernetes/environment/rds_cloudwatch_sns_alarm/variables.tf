variable "db_instance_ids" {
  description = "The instance ID of the RDS database instance that you want to monitor."
  type        = list(string)
}

variable "lambda_function_arn" {
  description = "The ARN of the lambda function which will subscribe to the sns topic"
  type        = string
}

variable "env_name" {}

