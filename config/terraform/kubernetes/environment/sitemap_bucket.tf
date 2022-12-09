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

resource "helm_release" "sitemap-cronjob" {
  chart               = "cronjob-sitemap"
  name                = "sitemap-cronjob"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password
  version             = "0.0.25"

  set {
    name  = "env"
    value = var.env_name
  }
}
