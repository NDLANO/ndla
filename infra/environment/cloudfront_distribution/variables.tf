variable "env_name" {
  type        = string
  description = "Name of the environment"
}

variable "domain_name" {
  description = "Domain name for the bucket"
}

variable "domain_endpoint" {
  description = "Website endpoint for bucket"
}

variable "zone_id" {
  description = "ID of Zone to put DNS records"
}

variable "origin_path" {
  description = "The path to the origin."
  type        = string
  default     = ""
}

variable "forward_query_string" {
  description = "A boolean to indicate whether to forward query strings."
  type        = bool
  default     = false
}

variable "forward_host" {
  description = "Whether to forward the Host header to the origin."
  type        = bool
  nullable    = false
  default     = false
}

variable "origin_protocol_policy" {
  description = "The protocol policy for the origin."
  type        = string
  default     = "http-only"
}

variable "enable_additional_metrics" {
  description = "Whether to enable additional metrics like cache hit rate, origin latency, etc."
  type        = bool
  nullable    = false
  default     = false
}

variable "is_s3_origin" {
  description = "Whether the origin is a native S3 bucket (uses OAC instead of custom origin config)."
  type        = bool
  default     = false
}

variable "normalize_double_slashes" {
  description = "When true, attaches a CloudFront Function that rewrites consecutive slashes in the URI to a single slash before cache lookup."
  type        = bool
  default     = false
}
