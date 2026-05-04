locals {


  map_users = [
    {
      userarn  = "arn:aws:iam::784120951859:user/jonnat"
      username = "jonnat"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/gv"
      username = "gv"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/travisci-release"
      username = "travisci-release"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/joncar"
      username = "joncar"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/amatho"
      username = "amatho"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/irle"
      username = "irle"
      groups   = ["system:masters"]
    }
  ]

  # Additional AWS account numbers to add to the aws-auth configmap.
  map_accounts = [
    "784120951859",
  ]

  map_roles = [
    {
      rolearn  = try(data.aws_iam_role.karpenter-node-role.0.arn, null)
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:bootstrappers", "system:nodes"]
    }
  ]

}

data "aws_iam_role" "karpenter-node-role" {
  count = var.env_name == "local" ? 0 : 1
  name  = "karpenter-node-role-${var.env_name}"
}

resource "kubernetes_config_map" "auth_aws" {
  count = var.env_name == "local" ? 0 : 1
  metadata {
    name      = "aws-auth"
    namespace = "kube-system"
  }

  data = {
    mapAccounts = jsonencode(local.map_accounts)
    mapUsers    = jsonencode(local.map_users)
    mapRoles    = jsonencode(local.map_roles)
  }
}
