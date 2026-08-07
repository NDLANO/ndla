module "fluent_bit_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "fluent-bit"
  attach_custom_policy = true

  policy_statements = [
    {
      effect = "Allow"
      actions = [
        "logs:CreateLogStream",
        "logs:CreateLogGroup",
        "logs:PutLogEvents",
        "logs:PutRetentionPolicy"
      ]
      resources = ["*"]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "fluent-bit"
    }
  }
}
