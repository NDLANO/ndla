variable "env_name" {
  type        = string
  description = "Environment name (e.g. test, staging, prod). Used in resource naming and tagging."
}

variable "service_name" {
  type        = string
  description = "Short name of the service this copy job feeds (e.g. \"hub\", \"ca\"). Used to disambiguate IAM resources within an environment."
}

variable "source_bucket_name" {
  type        = string
  description = "Name of the source S3 bucket in the external bucket-owner's account (no \"arn:aws:s3:::\" prefix). The bucket owner must attach a bucket policy granting this module's role read access — see the `source_bucket_policy_json` output."
}

variable "source_account_id" {
  type        = string
  description = "AWS account ID that owns the source bucket. Currently used only as documentation in outputs; included so the value travels with the module configuration."
}

variable "destination_bucket_name" {
  type        = string
  description = "Name of the destination S3 bucket in THIS account. Created elsewhere (e.g. alongside the consuming service). Copied objects, manifests, and reports all live in this bucket under separate prefixes by default."
}
