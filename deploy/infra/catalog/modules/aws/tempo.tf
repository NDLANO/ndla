locals {
  tempo_bucket_name = "${var.env_name}.tempo.ndla"
}

resource "aws_s3_bucket" "tempo_s3_bucket" {
  bucket = local.tempo_bucket_name

  tags = {
    Customer = "NDLA"
    Name     = local.tempo_bucket_name
  }
}

resource "aws_s3_bucket_public_access_block" "tempo-s3-public-access-block" {
  bucket = aws_s3_bucket.tempo_s3_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_lifecycle_configuration" "tempo-s3-lifecycle" {
  bucket = aws_s3_bucket.tempo_s3_bucket.id

  rule {
    id     = "expire-traces"
    status = "Enabled"

    filter {}

    expiration {
      days = 90
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

output "tempo-s3-bucket-name" {
  value = aws_s3_bucket.tempo_s3_bucket.id
}

output "tempo-s3-bucket-region" {
  value = aws_s3_bucket.tempo_s3_bucket.region
}

module "tempo_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "tempo"
  attach_custom_policy = true

  policy_statements = [
    {
      sid    = "AllowTempoS3"
      effect = "Allow"
      actions = [
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ]
      resources = [
        aws_s3_bucket.tempo_s3_bucket.arn,
        "${aws_s3_bucket.tempo_s3_bucket.arn}/*"
      ]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "monitoring"
      service_account = "tempo"
    }
  }
}
