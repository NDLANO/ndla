variable "env_name" {
  type = string
}

variable "account_id" {
  type = string
}

variable "aws_region" {
  type = string
}

variable "environment" {
  description = "Outputs from the environment's main unit"
  type        = any
}

variable "max_cluster_nodes" {
  type = number
}

variable "num_pod_replica_overrides" {
  type    = map(map(number))
  default = {}
}

variable "enable_matomo" {
  type = bool
}

variable "enable_nodebb" {
  type    = bool
  default = true
}

variable "enable_bookstack" {
  type    = bool
  default = true
}

variable "enable_edlib" {
  type    = bool
  default = false
}

variable "edlib_version" {
  type    = string
  default = null
}
