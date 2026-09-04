variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "max_cluster_nodes" {
  type        = number
  description = "The maximum number of nodes (in addition to the existing 'static' nodes) that Karpenter should be allowed to scale up"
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

variable "elasticsearch" {
  description = "Whether or not to install elasticsearch clusters"
  default     = true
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

variable "enable_edlib" {
  description = "Whether Edlib (Hub + Content Author + Meilisearch) should be installed or not"
  type        = bool
  default     = false
}

variable "edlib_version" {
  description = "Version of Edlib to install"
  type        = string
  default     = null
}


variable "edlib_ca_h5p_storage_claim" {
  description = "Name of a PVC to mount at /app/storage/app in Content Author (for persistent H5P library storage). Leave null to use ephemeral pod storage (acceptable when FILESYSTEM_DISK=s3)."
  type        = string
  default     = null
}

variable "enable_bookstack_cronjob" {
  description = "Whether bookstack cronjob should be installed and own image used"
  type        = bool
  default     = false
}
