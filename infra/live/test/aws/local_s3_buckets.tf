# Buckets for use by local components

provider "aws" {
  alias               = "central_local"
  region              = "eu-central-1"
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Environment = "local"
      Terraform   = "true"
    }
  }
}

resource "aws_s3_bucket" "local_images_s3_bucket" {
  provider = aws.central_local
  bucket   = "local.images.ndla"
  tags = {
    Customer = "NDLA"
    Name     = "local.images.ndla"
  }
}

locals {
  local_article_attachments_bucket = "local.article-attachments.ndla"
}
resource "aws_s3_bucket" "local_article_attachments_bucket" {
  provider = aws.central_local
  bucket   = local.local_article_attachments_bucket

  tags = {
    Customer = "NDLA"
    Name     = "local.article-attachments.ndla"
  }
}

resource "aws_s3_bucket_cors_configuration" "local_article_attachments_bucket_cors_configuration" {
  provider = aws.central_local
  bucket   = local.local_article_attachments_bucket
  cors_rule {
    allowed_methods = ["HEAD"]
    allowed_headers = ["*"]
    allowed_origins = ["*"]
  }
}

resource "aws_s3_bucket" "local_audio_s3_bucket" {
  bucket = "local.audio.ndla"

  tags = {
    Customer = "NDLA"
    Name     = "local.audio.ndla"
  }
}

resource "aws_s3_bucket" "local_edlib_hub_bucket" {
  bucket = "local.h5p-hub.ndla"

  tags = {
    Customer = "NDLA"
    Name     = "local.h5p-hub.ndla"
  }
}
resource "aws_s3_bucket" "local_edlib_ca_bucket" {
  bucket = "local.h5p-contentauthor.ndla"

  tags = {
    Customer = "NDLA"
    Name     = "local.h5p-contentauthor.ndla"
  }
}
