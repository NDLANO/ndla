language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.59.0"
    }
    onepassword = {
      source  = "1Password/onepassword"
      version = "3.3.1"
    }
    github = {
      source  = "integrations/github"
      version = "6.13.0"
    }
  }
}

locals {
  module_versions = {
    # renovate: datasource=terraform-module depName=terraform-aws-modules/eks/aws
    eks = "21.30.2"
    # renovate: datasource=terraform-module depName=terraform-aws-modules/eks-pod-identity/aws
    eks_pod_identity = "2.11.0"
    # renovate: datasource=terraform-module depName=terraform-aws-modules/lambda/aws
    lambda = "8.13.3"
    # renovate: datasource=terraform-module depName=terraform-aws-modules/vpc/aws
    vpc = "6.9.0"
  }
}
