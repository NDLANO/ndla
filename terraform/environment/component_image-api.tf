module "image-api-postgres" {
  source = "./database"

  name     = "image-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "image_api_instance_type", "db.t3.small")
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

module "image_api_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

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
