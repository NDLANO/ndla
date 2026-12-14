module "image-api-postgres" {
  source = "./database"

  name     = "image-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "image_api_instance_type", "db.t4g.small")
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false
}

module "image-api-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "images.2.ndla"
  versioning  = true
}

output "image-api-s3-bucket-name" {
  value = module.image-api-s3.bucket-name
}

locals {
  image_api_cf_domain = "images.${var.dns_root_domain}"
}

module "image_api_cloudfront" {
  source = "./cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  depends_on = [aws_cloudwatch_log_resource_policy.cloudfront_vended_logs]

  domain_name               = local.image_api_cf_domain
  origin_domain_name        = local.ingress_domain_name
  zone_id                   = data.aws_route53_zone.env-ndla-no.zone_id
  env_name                  = var.env_name
  origin_path               = "/image-api/raw"
  allowed_methods           = ["GET", "HEAD", "OPTIONS"]
  forward_query_string      = true
  forward_host              = true
  enable_access_logs        = true
  enable_additional_metrics = true
}

resource "aws_route53_record" "images_ndla_no_A" {
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "${local.image_api_cf_domain}."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.image_api_cloudfront.cloudfront_domain_name
    zone_id                = module.image_api_cloudfront.cloudfront_hosted_zone_id
  }
}

module "image_api_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "image-api"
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
      resources = [module.image-api-s3.bucket_arn, "${module.image-api-s3.bucket_arn}/*"]
      effect    = "Allow"
    },
    {
      actions = [
        "cloudfront:CreateInvalidation",
      ]
      resources = [module.image_api_cloudfront.cloudfront_distribution_arn]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "image-api"
    }
  }
}
