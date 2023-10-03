locals {
  domain_name = replace("statisk.${var.env_name}.ndla.no", "prod.", "")
}

resource "aws_s3_bucket" "static-uploaded-bucket" {
  bucket = local.domain_name

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.domain_name
  }
}

resource "aws_s3_bucket_acl" "static-bucket-acl" {
  bucket = aws_s3_bucket.static-uploaded-bucket.id
  acl    = "public-read"
}

resource "aws_s3_bucket_policy" "static-bucket-policy" {
  bucket = aws_s3_bucket.static-uploaded-bucket.id
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "S3PolicyId1",
  "Statement": [
      {
          "Sid": "IPAllow",
          "Effect": "Allow",
          "Principal": "*",
          "Action": "s3:Get*",
          "Resource": "arn:aws:s3:::${local.domain_name}/*"
      },
      {
        "Sid": "AccountAllow",
        "Effect": "Allow",
        "Principal": {
          "AWS": [
            "arn:aws:iam::784120951859:root"
          ]
        },
        "Action": "s3:*",
        "Resource": [
          "arn:aws:s3:::${local.domain_name}/*"
        ]
      }
  ]
}
POLICY
}

resource "aws_s3_bucket_cors_configuration" "static-bucket-cors-configuration" {
  bucket = aws_s3_bucket.static-uploaded-bucket.id
  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET"]
    allowed_origins = ["*"]
  }
}

resource "aws_s3_bucket_website_configuration" "static-bucket-website-configuration" {
  bucket = aws_s3_bucket.static-uploaded-bucket.id

  index_document {
    suffix = "index.html"
  }
}
