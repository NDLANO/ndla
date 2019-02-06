
# Buckets for use by local components
resource "aws_s3_bucket" "local_images_s3_bucket" {
  bucket = "local.images.ndla"
  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.images.ndla"
  }
}
resource "aws_s3_bucket" "local_article_attachments_bucket" {
  bucket = "local.article-attachments.ndla"

  tags {
    Customer = "NDLA"
    Environment = "local"
    Name = "local.article-attachments.ndla"
  }
}
