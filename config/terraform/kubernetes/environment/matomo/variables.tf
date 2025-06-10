variable "env_name" {
  type        = string
  description = "The name of the environment in which the database will be created"
}

variable "db_vpc_private_subnets" {
  type        = list(string)
  description = "A list of VPC subnet ids"
}

variable "db_eks_worker_security_group_id" {
  type        = list(string)
  description = "The id of the security group ids to associate"
}

variable "db_components" {
  type        = map(string)
  description = "A map containing overriding database settings for a specific component"
}

variable "db_alarms_sns_topic_arn" {
  description = "The sns queue to which alarm events will be pushed"
  type        = string
}

variable "mysql_engine_version" {
  description = "The version of mysql to use"
  type        = string
}

variable "worker_private_subnets" {
  type        = list(string)
  description = "A list of VPC subnet ids"
}

variable "efs_sg_id" {
  type        = string
  description = "The security group id associated with the efs"
}

variable "alarms_sns_topic_arn" {
  description = "The sns queue to which alarm events will be pushed"
  type        = string
}
