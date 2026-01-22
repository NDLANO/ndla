# Bucket to store sitemaps
locals {
  sitemap-bucket-name = "${replace(var.env_name, "_", "-")}.sitemap.ndla"
}

resource "aws_s3_bucket" "sitemaps" {
  bucket = local.sitemap-bucket-name
  tags = {
    Customer = "NDLA"
    Name     = local.sitemap-bucket-name
  }
}

resource "aws_s3_bucket_acl" "sitemap-acl" {
  bucket = local.sitemap-bucket-name
  acl    = "public-read"
}

resource "aws_s3_bucket_policy" "sitemaps-policy" {
  bucket = local.sitemap-bucket-name
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Id": "S3SitemapPolicy",
    "Statement": [
        {
            "Sid": "IPAllow",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:Get*",
            "Resource": "arn:aws:s3:::${local.sitemap-bucket-name}/*",
            "Condition": {
                "StringLike": {
                    "aws:Referer": "ndla_proxy"
                }
            }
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
            "arn:aws:s3:::${local.sitemap-bucket-name}/*"
          ]
        }
    ]
}
POLICY

}
