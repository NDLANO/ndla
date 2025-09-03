variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "min_worker_instances" {
  type        = string
  description = "The minimum number of worker nodes to be present in the cluster at any given time"
  default     = "4"
}

variable "ingress_domain_name" {
  type        = string
  description = "The hostname of the ingress handling all ingress traffic to the cluster"
  default     = ""
}

variable "domain_name" {
  type        = string
  description = "Override the automatically created domain name for this environment"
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

variable "env-zone-id-override" {
  type        = string
  description = "The zone-id to use for env.ndla.no / ndla.no domain to use. Should only need to be overidden in tld environment (for ndla.no)"
  default     = null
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
