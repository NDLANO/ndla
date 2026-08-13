variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "ingress_domain_name" {
  type        = string
  nullable    = false
  description = "The hostname of the ingress handling all ingress traffic to the cluster"
  default     = ""
}

variable "vpc_availability_zones" {
  type        = list(string)
  description = "Availability zones for the VPC"
  default     = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
}

variable "db_components" {
  type        = map(string)
  description = "A map containing overriding database settings for a specific component"
  default     = {}
}

variable "enable_matomo" {
  description = "Whether to deploy matomo analytics in environment or not"
  type        = bool
}

variable "enable_nodebb" {
  description = "Whether to deploy nodebb in environment or not"
  type        = bool
}

variable "enable_bookstack" {
  description = "Whether to deploy bookstack in environment or not"
  type        = bool
}

variable "enable_edlib" {
  description = "Whether to provision Edlib (Hub + Content Author) infrastructure in the environment or not"
  type        = bool
  default     = false
}

variable "enable_edlib_urls" {
  description = "Whether to provision URLs for Edlib (Hub + Content Author) infrastructure in the environment or not"
  type        = bool
  default     = false
}

variable "enable_bookstack_cronjob" {
  description = "Whether bookstack EBS for cronjob should be created"
  type        = bool
  default     = false
}
