variable "env_name" {
  type        = string
  nullable    = false
  description = "The name of the environment"
}

variable "tld" {
  type        = string
  nullable    = false
  description = "The domain the Gateway certificate is issued for, along with its subdomains"
}

variable "cluster_issuer_name" {
  type        = string
  nullable    = false
  description = "The name of the cert-manager cluster issuer to use for issuing certificates"
}

variable "aws_count" {
  type        = number
  nullable    = false
  description = "1 if running on AWS, 0 otherwise — toggles NLB / PROXY protocol annotations"
}
