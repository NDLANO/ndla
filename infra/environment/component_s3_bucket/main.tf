locals {
  bucket_name = "${replace(var.env_name, "_", "-")}.${var.bucket_name}"
}

resource "aws_s3_bucket_policy" "s3_bucket_policy" {
  bucket = local.bucket_name
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "S3PolicyId1",
  "Statement": [
      {
          "Sid": "IPAllow",
          "Effect": "Allow",
          "Principal": "*",
          "Action": [
            "s3:GetObject"
          ],
          "Resource": "arn:aws:s3:::${local.bucket_name}/*"
      }
  ]
}
POLICY
}

resource "aws_s3_bucket" "s3_bucket" {
  bucket = local.bucket_name

  tags = {
    Customer = "NDLA"
    Name     = local.bucket_name
  }
}

resource "aws_s3_bucket_cors_configuration" "s3_bucket_cors_configuration" {
  for_each = { for c in var.cors_rules : c.cors_name => c }
  bucket   = local.bucket_name

  cors_rule {
    allowed_methods = each.value.allowed_methods
    allowed_origins = each.value.allowed_origins
    allowed_headers = each.value.allowed_headers
  }
}

resource "aws_s3_bucket_ownership_controls" "this" {
  bucket = aws_s3_bucket.s3_bucket.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "this" {
  count  = var.versioning ? 1 : 0
  bucket = aws_s3_bucket.s3_bucket.id
  versioning_configuration {
    status = "Enabled"
  }
}
