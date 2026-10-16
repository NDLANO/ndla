module "myndla-api-postgres" {
  source = "./database"

  name     = "myndla-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class = lookup(
    var.db_components,
    "myndla_api_instance_type",
    "db.t4g.small",
  )
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false
}

module "myndla_api_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "myndla-api"
  attach_custom_policy = true

  policy_statements = [
    {
      actions = [
        "ses:SendEmail",
        "ses:SendRawEmail"
      ]
      resources = ["*"]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "myndla-api"
    }
  }
}
