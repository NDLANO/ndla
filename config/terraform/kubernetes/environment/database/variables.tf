variable "name" {
  type = "string"
  description = "The name of the component using this database"
}

variable "env_name" {
  type = "string"
  description = "The name of the environment in which the database will be created"
}

variable "security_group_id" {
  type = "string"
  description = "The id of the security group ids to associate"
}

variable "subnet_ids" {
  type = "list"
  description = "A list of VPC subnet ids"
}


variable "major_engine_version" {
  type = "string"
  description = "The major database engine version"
  default = "9.6"
}

variable "engine_version" {
  type = "string"
  description = "The database engine version"
  default = "9.6.3"
}

variable "db_family" {
  type = "string"
  description = "The family of the DB parameter group"
  default = "postgres9.6"
}

variable "instance_class" {
  type = "string"
  description = "The database instance class"
  default = "db.t2.micro"
}

variable "deletion_protection" {
  type = "string"
  description = "The database can't be deleted when this value is set to true"
  default = false
}
