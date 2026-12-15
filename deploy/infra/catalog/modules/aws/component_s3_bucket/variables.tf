variable "env_name" {}
variable "bucket_name" {}

variable "cors_rules" {
  type = list(object({
    cors_name       = string
    allowed_methods = list(string)
    allowed_headers = list(string)
    allowed_origins = list(string)
  }))
  default = []
}

variable "versioning" {
  type        = bool
  description = "Whether to enable versioning on the S3 bucket. NOTE: Disabling this after having versioning enabled will not actually disable versioning (not allowed in S3 API), you must disable versioning in AWS console manually."
}

variable "bucket_policy" {
  type        = string
  description = "The bucket policy to apply to the S3 bucket. If not provided, a default public-read policy will be created."
  default     = ""
}
