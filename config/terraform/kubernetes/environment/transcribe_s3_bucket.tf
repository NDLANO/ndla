module "transcriptions-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "transcribe.ndla"

  force_destroy = false
}
