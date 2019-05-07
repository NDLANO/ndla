# Buckets for use by local components
# TODO: Lokale S3 buckets
# TODO: Spolebucket
# TODO: Sitemap bucket
/*
resource "aws_s3_bucket" "local_images_s3_bucket" {
  region = "eu-central-1"
  bucket = "local.images.ndla"
  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.images.ndla"
  }
}
resource "aws_s3_bucket" "local_article_attachments_bucket" {
  region = "eu-central-1"
  bucket = "local.article-attachments.ndla"

  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.article-attachments.ndla"
  }
}

resource "aws_s3_bucket" "local_audio_s3_bucket" {
  region = "eu-central-1"
  bucket = "local.audio.ndla"

  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.audio.ndla"
  }
}
*/

