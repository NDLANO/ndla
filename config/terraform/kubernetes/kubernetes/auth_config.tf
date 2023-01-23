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
      userarn  = "arn:aws:iam::784120951859:user/hliodden"
      username = "hliodden"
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
    }

  ]

  # Additional AWS account numbers to add to the aws-auth configmap.
  map_accounts = [
    "784120951859",
  ]

 map_roles = [
    {
      rolearn  = data.terraform_remote_state.environment.outputs.eks_role_name
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:masters"]
    },
    {
      rolearn  = data.terraform_remote_state.environment.outputs.eks_role_name
      username = "system:node:{{EC2PrivateDNSName}}"
      groups   = ["system:bootstrappers", "system:nodes"]
    },
 ]

}
  resource "kubernetes_config_map" "auth_aws" {
  metadata {
    name = "aws-auth"
    namespace = "kube-system"
  }

  data = {
    mapAccounts = local.map_accounts[0]
    mapUsers = jsonencode(local.map_users)
    mapRoles = jsonencode(local.map_roles)
  }
}