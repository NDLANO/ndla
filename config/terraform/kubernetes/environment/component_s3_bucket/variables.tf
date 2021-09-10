variable "env_name" {}
variable "bucket_name" {}
variable "force_destroy" { default = false }

variable "cors_rules" {
  type = list(object({
    allowed_methods = list(string)
    allowed_headers = list(string)
    allowed_origins = list(string)
  }))
  default = []
}
