variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "kgateway" {
  type = object({
    namespace             = string
    edge_gateway_name     = string
    internal_gateway_name = string
    jwt_sub_header        = string
  })
  nullable    = false
  description = "The kgateway output of the platform unit: the Gateways that HTTPRoutes attach to"
}

variable "dns_root_domain" {
  type        = string
  nullable    = false
  description = "Domain of the environment's Route53 zone, which the hostnames of the services are under"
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

variable "enable_mcp_server" {
  description = "Whether the MCP server should be installed and routed at api.<domain>/mcp"
  type        = bool
  default     = false
}

variable "enable_dev_tunnel" {
  description = "Whether `ndla dev tunnel` can be used (installs the service account its tunnel pods use, and its janitor)"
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
