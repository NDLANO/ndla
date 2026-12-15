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
  bucket = aws_s3_bucket.sitemaps.bucket
  acl    = "private"
}

resource "aws_s3_bucket_public_access_block" "sitemaps" {
  bucket                  = aws_s3_bucket.sitemaps.bucket
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_policy" "sitemaps" {
  bucket = aws_s3_bucket.sitemaps.bucket
  policy = data.aws_iam_policy_document.sitemaps.json
}

data "aws_iam_policy_document" "sitemaps" {
  statement {
    sid       = "AllowPublicAccess"
    effect    = "Allow"
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.sitemaps.arn}/*"]
    principals {
      type        = "AWS"
      identifiers = ["*"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:Referer"
      values   = ["ndla_proxy"]
    }
  }
}

module "cronjob_sitemap_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "cronjob-sitemap"
  attach_custom_policy = true

  policy_statements = [
    {
      actions = [
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:PutObjectAcl",
        "s3:PutObjectTagging",
        "s3:DeleteObject",
        "s3:DeleteObjectVersion"
      ]
      resources = [aws_s3_bucket.sitemaps.arn, "${aws_s3_bucket.sitemaps.arn}/*"]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "cronjob-sitemap"
    }
  }
}
