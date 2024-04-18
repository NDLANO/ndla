variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "num_pod_replica_overrides" {
  type        = map(map(number))
  description = "A map containing overriding replica settings for all components, key is component name and value is map with min and max values"
  default     = {}
}

variable "enable_matomo" {
  description = "Whether to deploy matomo analytics in environment or not"
  type        = bool
}

variable "new_elasticsearch" {
  description = "Whether or not to use the new elasticsearch containers :^)"
}

variable "enable_linkerd" {
  description = "Whether to enable linkerd installation in environment"
  default     = false
}

variable "crd_applied" {
  description = "Whether the CRD's from the helm charts has been applied or not"
  default     = true
}

variable "enable_nodebb" {
  description = "Whether nodebb should be installed or not"
  type        = bool
  default     = true
}

variable "enable_bookstack" {
  description = "Whether bookstack should be installed or not"
  type        = bool
  default     = true
}

variable "enable_bookstack_cronjob" {
  description = "Whether bookstack cronjob should be installed and own image used"
  type        = bool
  default     = false
}

variable "disable_tf_ingress" {
  type = bool
}

variable "old_ingress_chart" {
  type = bool
}
