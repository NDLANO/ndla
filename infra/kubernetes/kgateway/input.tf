variable "gateway_api" {
  type        = any
  nullable    = false
  description = "Dummy variable to force a dependency on the K8s Gateway API CRDs"
}

variable "env_name" {
  type        = string
  nullable    = false
  description = "The name of the environment"
}

variable "host_helpers" {
  type        = map(string)
  nullable    = false
  description = "A map of host helpers to use for constructing hostnames"
}

variable "cluster_issuer_name" {
  type        = string
  nullable    = false
  description = "The name of the cert-manager cluster issuer to use for issuing certificates"
}

variable "helm_repositories" {
  type        = map(object({ url = string }))
  nullable    = false
  description = "A map of helm repositories to use for installing charts"
}

variable "aws_count" {
  type        = number
  nullable    = false
  description = "1 if running on AWS, 0 otherwise — toggles NLB / PROXY protocol annotations"
}

variable "enable_matomo" {
  type        = bool
  nullable    = false
  description = "Whether matomo / metabase / airbyte are deployed in this environment — gates the corresponding HTTPRoutes"
}

variable "enable_edlib" {
  description = "Whether Edlib (Hub + Content Author + Meilisearch) should be installed or not"
  type        = bool
  default     = false
}

variable "environment" {
  type        = any
  nullable    = false
  description = "'environment' remote state (or fallback environment)"
}
