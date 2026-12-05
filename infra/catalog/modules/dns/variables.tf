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

variable "dns_root_domain" {
  type        = string
  description = "Domain of the environment's Route53 zone"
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
