variable "env_name" {
  type        = string
  description = "Name of the environment"
}

variable "zone_id" {
  description = "ID of Zone to put DNS records"
}

variable "create_dns_records" {
  type        = bool
  description = "Whether to create DNS records or not"
}
