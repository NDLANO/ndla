variable "env_name" {
  type        = string
  description = "Name of the environment"
}

variable "domain_name" {
  description = "Domain name for the bucket"
}

variable "domain_endpoint" {
  description = "Website endpoint for bucket"
}

variable "zone_id" {
  description = "ID of Zone to put DNS records"
}
