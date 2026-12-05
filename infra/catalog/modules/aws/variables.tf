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

variable "lookup_ingress_domain_name" {
  type        = bool
  nullable    = false
  description = "Whether to look up the edge NLB created by the kubernetes unit. Disable on the first apply of a new environment, before that NLB exists."
  default     = true
}

variable "ingress_domain_name" {
  type        = string
  nullable    = false
  description = "Overrides the looked up hostname of the edge NLB handling all ingress traffic to the cluster"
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

variable "dns_root_domain" {
  type        = string
  description = "Domain of the environment's Route53 zone, created by the dns unit"
}
