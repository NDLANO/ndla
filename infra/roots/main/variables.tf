variable "env_name" {
  type = string
}

variable "account_id" {
  type = string
}

variable "aws_region" {
  type = string
}

variable "auth0_custom_domain_record" {
  type = string
}

variable "ingress_domain_name" {
  type    = string
  default = ""
}

variable "lookup_ingress_domain_name" {
  type    = bool
  default = true
}

variable "db_components" {
  type    = map(string)
  default = {}
}

variable "enable_matomo" {
  type = bool
}

variable "enable_nodebb" {
  type = bool
}

variable "enable_bookstack" {
  type = bool
}

variable "enable_edlib" {
  type    = bool
  default = false
}

variable "enable_edlib_urls" {
  type    = bool
  default = false
}
