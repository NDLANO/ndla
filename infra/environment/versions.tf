language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = "6.53.0"
      configuration_aliases = [aws.virginia]
    }

    onepassword = {
      source  = "1Password/onepassword"
      version = "3.3.1"
    }
  }
}

locals {
  module_versions = {
    eks              = "21.24.0" # terraform-aws-modules/eks/aws
    eks_pod_identity = "2.8.1"   # terraform-aws-modules/eks-pod-identity/aws
    lambda           = "8.1.0"   # terraform-aws-modules/lambda/aws
    vpc              = "6.0.1"   # terraform-aws-modules/vpc/aws
  }
}
