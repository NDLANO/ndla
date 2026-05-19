variable "gateway_api" {
  type        = any
  nullable    = false
  description = "Dummy variable to force a dependency on the K8s Gateway API CRDs"
}

variable "env_name" {
  type        = string
  description = "The name of the environment"
}

variable "host_helpers" {
  type        = map(string)
  description = "A map of host helpers to use for constructing hostnames"
}

variable "cluster_issuer_name" {
  type        = string
  description = "The name of the cert-manager cluster issuer to use for issuing certificates"
}

variable "helm_repositories" {
  type        = map(object({ url = string }))
  description = "A map of helm repositories to use for installing charts"
}

variable "enable_matomo" {
  type        = bool
  description = "Whether to enable Matomo and Metabase ingress rules"
}

variable "aws_count" {
  type = number
}

variable "enable_kgateway" {
  type     = bool
  nullable = false
}
