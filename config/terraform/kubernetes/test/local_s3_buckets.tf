# Buckets for use by local components
provider "aws" {
  alias  = "central"
  region = "eu-central-1"
}
resource "aws_s3_bucket" "local_images_s3_bucket" {
  provider = aws.central
  region   = "eu-central-1"
  bucket   = "local.images.ndla"
  tags = {
    Customer    = "NDLA"
    Environment = "local"
    Name        = "local.images.ndla"
  }
}
resource "aws_s3_bucket" "local_article_attachments_bucket" {
  provider = aws.central
  region   = "eu-central-1"
  bucket   = "local.article-attachments.ndla"

  tags = {
    Customer    = "NDLA"
    Environment = "local"
    Name        = "local.article-attachments.ndla"
  }

  cors_rule {
    allowed_methods = ["HEAD"]
    allowed_headers = ["*"]
    allowed_origins = ["*"]
  }
}

resource "aws_s3_bucket" "local_audio_s3_bucket" {
  provider = aws.central
  region   = "eu-central-1"
  bucket   = "local.audio.ndla"

  tags = {
    Customer    = "NDLA"
    Environment = "local"
    Name        = "local.audio.ndla"
  }
}
