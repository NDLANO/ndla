locals {
  transcribe_bucket_name = "${replace(var.env_name, "_", "-")}.transcribe.ndla"
}

resource "aws_s3_bucket" "transcription_s3_bucket" {
  bucket = local.transcribe_bucket_name

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.transcribe_bucket_name
  }
}

resource "aws_s3_bucket_public_access_block" "transcriptions-s3-public-access-block" {
  bucket = local.transcribe_bucket_name

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}