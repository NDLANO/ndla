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
      userarn  = "arn:aws:iam::784120951859:user/bartra"
      username = "bartra"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/joncar"
      username = "joncar"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/katrinewist"
      username = "katrinewist"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/mapoken"
      username = "mapoken"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/evejoh"
      username = "evejoh"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/synnove.halle"
      username = "synnove.halle"
      groups   = ["system:masters"]
    }

  ]

  # Additional AWS account numbers to add to the aws-auth configmap.
  map_accounts = [
    "784120951859",
  ]

  map_roles = [
    {
      rolearn  = data.aws_iam_role.spotscalinggroup-new-node-role.arn
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:masters"]
    },
    {
      rolearn  = data.aws_iam_role.spotscalinggroup-new-node-role.arn
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:bootstrappers", "system:nodes"]
    },
    {
      rolearn  = data.aws_iam_role.ondemandscalinggroup-new-node-role.arn
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:masters"]
    },
    {
      rolearn  = data.aws_iam_role.ondemandscalinggroup-new-node-role.arn
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:bootstrappers", "system:nodes"]
    },
  ]

}

data "aws_iam_role" "spotscalinggroup-new-node-role" {
  name = "spotscalinggroup-new-node-role"
}

data "aws_iam_role" "ondemandscalinggroup-new-node-role" {
  name = "ondemandscalinggroup-new-node-role"
}

resource "kubernetes_config_map" "auth_aws" {
  metadata {
    name      = "aws-auth"
    namespace = "kube-system"
  }

  data = {
    mapAccounts = local.map_accounts[0]
    mapUsers    = jsonencode(local.map_users)
    mapRoles    = jsonencode(local.map_roles)
  }
}