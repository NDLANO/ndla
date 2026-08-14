# =====================================================================
# Edlib Hub
#
# Hub is a Laravel application that stores its metadata in PostgreSQL,
# uses Redis (Valkey) for cache/sessions/queue, and an S3 bucket for
# file uploads. Search is handled by Meilisearch.
# =====================================================================

module "edlib-hub-postgres" {
  count  = var.enable_edlib ? 1 : 0
  source = "./database"

  name     = "edlib-hub"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "edlib_hub_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false
}

module "edlib-hub-s3" {
  count  = var.enable_edlib ? 1 : 0
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "h5p-hub.ndla"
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
        # Allow S3 inventory and analytics to write to the bucket
        Sid    = "InventoryAndAnalyticsExamplePolicy"
        Effect = "Allow"
        Principal = {
          Service = "s3.amazonaws.com"
        }
        Action   = "s3:PutObject"
        Resource = "${module.edlib-hub-s3[0].bucket_arn}/*"
        Condition = {
          ArnLike = {
            "aws:SourceArn" = "arn:aws:s3:::edlib-ndla-${var.env_name}-hub"
          }
          StringEquals = {
            "aws:SourceAccount" = "980921752051",
            "s3:x-amz-acl"      = "bucket-owner-full-control"
          }
        }
      },
      {
        Sid       = "IPAllow",
        Effect    = "Allow",
        Principal = "*",
        Action = [
          "s3:GetObject"
        ],
        Resource = "arn:aws:s3:::${replace(var.env_name, "_", "-")}.h5p-hub.ndla/*"
      }
    ]
  })
}

# TODO: Remove when h5p import is no longer needed
module "hub_batch_copy_role" {
  count  = var.enable_edlib ? 1 : 0
  source = "./s3_batch_copy"

  env_name                = var.env_name
  service_name            = "edlib-hub"
  source_account_id       = "980921752051"
  source_bucket_name      = "edlib-ndla-${var.env_name}-hub"
  destination_bucket_name = module.edlib-hub-s3[0].bucket-name
}

module "edlib_hub_pod_identity" {
  count   = var.enable_edlib ? 1 : 0
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                 = "edlib-hub"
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
        module.edlib-hub-s3[0].bucket_arn,
        "${module.edlib-hub-s3[0].bucket_arn}/*",
      ]
      effect = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "edlib-hub"
    }
  }
}

resource "aws_route53_record" "edlib-hub" {
  count   = local.create_dns_records && var.enable_edlib && var.enable_edlib_urls ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "hub.h5p"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "edlib-root" {
  count   = local.create_dns_records && var.enable_edlib && var.enable_edlib_urls ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "h5p"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}
