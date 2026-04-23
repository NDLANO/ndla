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

variable "enable_bookstack_cronjob" {
  description = "Whether bookstack EBS for cronjob should be created"
  type        = bool
  default     = false
}

// TODO: Remove when fully migrated
variable "kgateway_ingress_domain_name" {
  type        = string
  nullable    = false
  description = "kgateway AWS LB domain name"
  default     = ""
}

// TODO: Remove when fully migrated
variable "use_network_load_balancer" {
  type        = bool
  nullable    = false
  description = "If true, point DNS to NLB zone ID. Otherwise, use classic ELB zone ID."
  default     = false
}
