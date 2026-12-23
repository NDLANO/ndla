variable "env_name" {
  type        = string
  description = "Name of the environment"
}

variable "name" {
  description = "Short name used when naming the resources belonging to this distribution. Defaults to the domain name with dots replaced by dashes."
  type        = string
  default     = null
}

variable "domain_name" {
  description = "Primary domain name of the distribution. Used as the certificate domain and as an alias."
  type        = string
}

variable "additional_domain_names" {
  description = "Extra domain names served by the distribution. Added as certificate SANs and as aliases."
  type        = list(string)
  nullable    = false
  default     = []
}

variable "zone_id" {
  description = "ID of Zone to put DNS records"
}

variable "origin_type" {
  description = "Which kind of origin the distribution points at. Must be one of \"s3\", \"s3_website\", or \"custom\"."
  type        = string
  nullable    = false
  default     = "custom"

  validation {
    condition     = contains(["s3", "s3_website", "custom"], var.origin_type)
    error_message = "origin_type must be one of \"s3\", \"s3_website\" or \"custom\"."
  }
}

variable "origin_domain_name" {
  description = "Domain name of the origin"
  type        = string
  nullable    = false
}

variable "origin_path" {
  description = "The path to the origin."
  type        = string
  default     = ""
}

variable "origin_protocol_policy" {
  description = "The protocol policy for the origin. Only used when `origin_type` is \"custom\"."
  type        = string
  default     = "https-only"
}

variable "origin_read_timeout" {
  description = "How long CloudFront waits for a response from the origin. Uses the CloudFront default when unset."
  type        = number
  default     = null
}

variable "origin_keepalive_timeout" {
  description = "How long CloudFront keeps an idle connection to the origin open. Uses the CloudFront default when unset."
  type        = number
  default     = null
}

variable "allowed_methods" {
  description = "HTTP methods CloudFront forwards to the origin. CloudFront only supports `[\"GET\", \"HEAD\"]`, `[\"GET\", \"HEAD\", \"OPTIONS\"]`, or all methods."
  type        = list(string)
  nullable    = false

  validation {
    condition = contains([
      "GET,HEAD",
      "GET,HEAD,OPTIONS",
      "DELETE,GET,HEAD,OPTIONS,PATCH,POST,PUT",
    ], join(",", sort(var.allowed_methods)))
    error_message = "allowed_methods must be [\"GET\", \"HEAD\"], [\"GET\", \"HEAD\", \"OPTIONS\"], or [\"GET\", \"HEAD\", \"OPTIONS\", \"PUT\", \"POST\", \"PATCH\", \"DELETE\"]."
  }
}

variable "cached_methods" {
  description = "HTTP methods CloudFront caches responses for."
  type        = list(string)
  nullable    = false
  default     = ["GET", "HEAD"]
}

variable "price_class" {
  description = "CloudFront price class, deciding which edge locations serve the distribution."
  type        = string
  nullable    = false
  default     = "PriceClass_100"
}

variable "is_ipv6_enabled" {
  description = "Whether the distribution answers on IPv6."
  type        = bool
  nullable    = false
  default     = false
}

variable "min_ttl" {
  description = "Minimum amount of seconds an object is cached."
  type        = number
  nullable    = false
  default     = 0
}

variable "default_ttl" {
  description = "Amount of seconds an object is cached when the origin does not send cache headers."
  type        = number
  nullable    = false
  default     = 300
}

variable "max_ttl" {
  description = "Maximum amount of seconds an object is cached, regardless of origin cache headers."
  type        = number
  nullable    = false
  default     = 31536000
}

variable "cache_key_headers" {
  description = "Additional headers to include in the cache key. `Origin` is always included, and so is `Host` when forwarding the host header."
  type        = list(string)
  nullable    = false
  default     = []
}

variable "cache_key_cookies" {
  description = "Cookies to include in the cache key. No cookies are part of the cache key by default."
  type        = list(string)
  nullable    = false
  default     = []
}

variable "forward_query_string" {
  description = "A boolean to indicate whether to forward query strings."
  type        = bool
  nullable    = false
  default     = false
}

variable "forward_cookies" {
  description = "Whether to forward all cookies to the origin. Cookies are only part of the cache key if listed in `cache_key_cookies`."
  type        = bool
  nullable    = false
  default     = false
}

variable "forward_host" {
  description = "Whether to forward the Host header to the origin."
  type        = bool
  nullable    = false
  default     = false
}

variable "enable_additional_metrics" {
  description = "Whether to enable additional metrics like cache hit rate, origin latency, etc."
  type        = bool
  nullable    = false
  default     = false
}

variable "normalize_double_slashes" {
  description = "When true, attaches a CloudFront Function that rewrites consecutive slashes in the URI to a single slash before cache lookup."
  type        = bool
  nullable    = false
  default     = false
}

variable "viewer_request_function_arn" {
  description = "ARN of a CloudFront Function to run on viewer requests. Mutually exclusive with `normalize_double_slashes`."
  type        = string
  default     = null

  validation {
    condition     = var.viewer_request_function_arn == null || !var.normalize_double_slashes
    error_message = "Only one viewer request function can be attached, so `viewer_request_function_arn` cannot be combined with `normalize_double_slashes`."
  }
}

variable "enable_access_logs" {
  description = "Whether to deliver CloudFront access logs to CloudWatch Logs. If used, you should add a `depends_on` for a CloudWatch Logs resource policy that allows vended logs."
  type        = bool
  nullable    = false
  default     = false
}

variable "access_log_retention_in_days" {
  description = "How long access logs are kept."
  type        = number
  nullable    = false
  default     = 90
}

variable "access_log_record_fields" {
  // Available fields: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/standard-logs-reference.html
  // CloudFront incurs charges for log delivery of over 750 bytes (per request), so keep that in mind when adding fields.
  description = "Which fields to include in the access logs."
  type        = list(string)
  nullable    = false
  default = [
    "x-edge-request-id",
    "c-ip",
    "c-country",
    "cs-method",
    "cs(Host)",
    "x-host-header",
    "cs-uri-stem",
    "cs-uri-query",
    "cs-protocol-version",
    "cs(Referer)",
    "cs(User-Agent)",
    "cs-bytes",
    "sc-status",
    "sc-bytes",
    "time-taken",
    "time-to-first-byte",
    "origin-fbl",
    "x-edge-location",
    "x-edge-detailed-result-type",
  ]
}

variable "enable_waf" {
  description = "Whether to put a WAF web ACL in front of the distribution."
  type        = bool
  nullable    = false
  default     = false
}

variable "waf_trusted_ip_addresses" {
  description = "CIDRs that are always allowed through the WAF."
  type        = list(string)
  nullable    = false
  default     = []
}

variable "waf_allow_upptime_bot" {
  description = "Whether to allow requests with the correct `ndla-upptime-bot` token through the WAF."
  type        = bool
  nullable    = false
  default     = false
}

variable "waf_block_sql_injection" {
  description = "Whether to block requests that look like SQL injection. Matches in cookies and other headers are only counted."
  type        = bool
  nullable    = false
  default     = false
}

variable "waf_rate_limit" {
  description = "Requests per five minutes from a single IP before the rate based rule matches. The rule only counts, it does not block."
  type        = number
  nullable    = false
  default     = 5000
}
