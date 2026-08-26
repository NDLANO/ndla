# =====================================================================
# Edlib Content Author
#
# Content Author is a Laravel application that stores its metadata in
# MariaDB, uses Redis (Valkey) for cache/sessions/Horizon queue, and an
# S3 bucket for H5P content / file uploads.
# =====================================================================

module "edlib-contentauthor-mariadb" {
  count  = var.enable_edlib ? 1 : 0
  source = "./database"

  name     = "edlib-contentauthor"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "edlib_contentauthor_instance_type", "db.t3.small")
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false

  port                 = "3306"
  engine               = "mariadb"
  engine_version       = "11.4.10"
  db_family            = "mariadb11.4"
  major_engine_version = "11.4"
}

module "edlib-contentauthor-s3" {
  count  = var.enable_edlib ? 1 : 0
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "h5p-contentauthor.ndla"
  versioning  = true

  cors_rules = [
    {
      cors_name       = "default"
      allowed_methods = ["GET", "HEAD"]
      allowed_headers = ["*"]
      allowed_origins = ["*"]
    }
  ]

  bucket_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "AllowCloudFrontOAC"
        Effect = "Allow"
        Principal = {
          Service = "cloudfront.amazonaws.com"
        }
        Action   = ["s3:GetObject", "s3:PutObject"]
        Resource = "${module.edlib-contentauthor-s3[0].bucket_arn}/*"
        Condition = {
          StringEquals = {
            "AWS:SourceArn" = module.edlib_contentauthor_cloudfront[0].cloudfront_distribution_arn
          }
        }
      },
      {
        # Allow S3 inventory and analytics to write to the bucket
        Sid    = "InventoryAndAnalyticsExamplePolicy"
        Effect = "Allow"
        Principal = {
          Service = "s3.amazonaws.com"
        }
        Action   = "s3:PutObject"
        Resource = "${module.edlib-contentauthor-s3[0].bucket_arn}/*"
        Condition = {
          ArnLike = {
            "aws:SourceArn" = "arn:aws:s3:::edlib-ndla-${var.env_name}-ca"
          }
          StringEquals = {
            "aws:SourceAccount" = "980921752051",
            "s3:x-amz-acl"      = "bucket-owner-full-control"
          }
        }
      }
    ]
  })
}

# TODO: Remove when h5p import is no longer needed
module "contentauthor_batch_copy_role" {
  count  = var.enable_edlib ? 1 : 0
  source = "./s3_batch_copy"

  env_name                = var.env_name
  service_name            = "edlib-contentauthor"
  source_account_id       = "980921752051"
  source_bucket_name      = "edlib-ndla-${var.env_name}-ca"
  destination_bucket_name = module.edlib-contentauthor-s3[0].bucket-name
}

locals {
  edlib_contentauthor_cdn_domain = "cdn.${local.dns_root_domain}"
}

module "edlib_contentauthor_cloudfront" {
  count  = var.enable_edlib ? 1 : 0
  source = "./cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name              = local.edlib_contentauthor_cdn_domain
  domain_endpoint          = module.edlib-contentauthor-s3[0].bucket_regional_domain_name
  zone_id                  = aws_route53_zone.env-ndla-no[0].zone_id
  env_name                 = var.env_name
  is_s3_origin             = true
  normalize_double_slashes = true
}

resource "aws_route53_record" "edlib_contentauthor_cdn" {
  count   = local.create_dns_records && var.enable_edlib && var.enable_edlib_urls ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[0].zone_id
  name    = local.edlib_contentauthor_cdn_domain
  type    = "A"

  alias {
    name                   = module.edlib_contentauthor_cloudfront[0].cloudfront_domain_name
    zone_id                = module.edlib_contentauthor_cloudfront[0].cloudfront_hosted_zone_id
    evaluate_target_health = false
  }
}


module "edlib_contentauthor_pod_identity" {
  count   = var.enable_edlib ? 1 : 0
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                 = "edlib-contentauthor"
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
      resources = [
        module.edlib-contentauthor-s3[0].bucket_arn,
        "${module.edlib-contentauthor-s3[0].bucket_arn}/*",
      ]
      effect = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "edlib-contentauthor"
    }
  }
}

resource "aws_route53_record" "edlib-contentauthor" {
  count   = local.create_dns_records && var.enable_edlib && var.enable_edlib_urls ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "ca.h5p"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}
