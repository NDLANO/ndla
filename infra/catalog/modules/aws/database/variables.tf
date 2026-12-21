variable "name" {
  type        = string
  description = "The name of the component using this database"
}

variable "env_name" {
  type        = string
  description = "The name of the environment in which the database will be created"
}

variable "security_group_id" {
  type        = list(string)
  description = "The id of the security group ids to associate"
}

variable "subnet_ids" {
  type        = list(string)
  description = "A list of VPC subnet ids"
}

variable "multi_az" {
  type        = bool
  description = "Whether or not the rds deployment should be multi-az or not"
}

variable "availability_zone" {
  type        = string
  description = "The Availability Zone of the RDS instance"
  default     = null
}

variable "engine" {
  type        = string
  description = "Database engine to use"
  default     = "postgres"
}

variable "major_engine_version" {
  type        = string
  description = "The major database engine version"
  default     = "17"
}

variable "option_group_name" {
  type        = string
  description = "The option group name to use for the database"
  default     = null
}

variable "create_option_group" {
  type        = bool
  description = "Create a database option group"
  default     = true
}

variable "engine_version" {
  type        = string
  description = "The database engine version"
  # renovate: datasource=endoflife-date depName=amazon-rds-postgresql
  default = "17.12"
}

variable "db_family" {
  type        = string
  description = "The family of the DB parameter group"
  default     = "postgres17"
}

variable "instance_class" {
  type        = string
  description = "The database instance class"
  default     = "db.t4g.micro"
}

variable "storage_size" {
  type        = number
  description = "Database storage size"
  default     = 20
}

variable "deletion_protection" {
  type        = string
  description = "The database can't be deleted when this value is set to true"
  default     = false
}

## Alarm thresholds
variable "alarms_sns_topic_arn" {
  description = "The sns queue to which alarm events will be pushed"
  type        = string
}

variable "burst_balance_threshold" {
  description = "The minimum percent of General Purpose SSD (gp2) burst-bucket I/O credits available."
  type        = string
  default     = 20
}

variable "cpu_utilization_threshold" {
  description = "The maximum percentage of CPU utilization."
  type        = string
  default     = 80
}

variable "cpu_credit_balance_threshold" {
  description = "The minimum number of CPU credits (t2 instances only) available."
  type        = string
  default     = 20
}

variable "disk_queue_depth_threshold" {
  description = "The maximum number of outstanding IOs (read/write requests) waiting to access the disk."
  type        = string
  default     = 64
}

variable "freeable_memory_threshold" {
  description = "The minimum amount of available random access memory in Byte."
  type        = string
  default     = 64000000

  # 64 Megabyte in Byte
}

variable "free_storage_space_threshold" {
  description = "The minimum amount of available storage space in Byte."
  type        = string
  default     = 2000000000

  # 2 Gigabyte in Byte
}

variable "swap_usage_threshold" {
  description = "The maximum amount of swap space used on the DB instance in Byte."
  type        = string
  default     = 256000000

  # 256 Megabyte in Byte
}

variable "apply_immediately" {
  type        = bool
  default     = true
  description = "Specifies whether any database modifications are applied immediately, or during the next maintenance window"
}

variable "allow_major_version_upgrade" {
  type        = bool
  default     = true
  description = "Indicates that major version upgrades are allowed."
}

variable "port" {
  type        = string
  default     = "5432"
  description = "Port for db to listen on"
}
