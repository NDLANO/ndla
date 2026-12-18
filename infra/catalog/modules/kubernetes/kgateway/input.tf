variable "gateway" {
  type = object({
    namespace             = string
    edge_gateway_name     = string
    internal_gateway_name = string
    jwt_sub_header        = string
  })
  nullable    = false
  description = "The kgateway Gateways from the platform unit"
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

variable "enable_mcp_server" {
  type        = bool
  nullable    = false
  description = "Whether the MCP server is deployed in this environment — gates its HTTPRoute"
}

variable "environment" {
  type        = any
  nullable    = false
  description = "'environment' remote state (or fallback environment)"
}

variable "monitoring_namespace" {
  type        = string
  nullable    = false
  description = "The namespace the OpenTelemetry collector runs in"
}
