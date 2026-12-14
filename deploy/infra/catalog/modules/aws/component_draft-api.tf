module "draft-api-postgres" {
  source = "./database"

  name     = "draft-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class            = lookup(var.db_components, "draft_api_instance_type", "db.t4g.small")
  alarms_sns_topic_arn      = aws_sns_topic.alert-topic.arn
  freeable_memory_threshold = 40000000
  multi_az                  = var.env_name == "prod" ? true : false
}

module "draft_api_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "draft-api"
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
      resources = [module.article-api-attachments-s3.bucket_arn, "${module.article-api-attachments-s3.bucket_arn}/*"]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "draft-api"
    }
  }
}
