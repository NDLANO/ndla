include "root" {
  path   = find_in_parent_folders("root.hcl")
  expose = true
}

terraform {
  source                   = "${find_in_parent_folders("catalog/modules")}//kubernetes"
  copy_terraform_lock_file = false
}

# The providers are generated here rather than kept in the module, since live/local/kubernetes uses it as a child module.
generate "providers" {
  path      = "providers.tf"
  if_exists = "overwrite_terragrunt"
  contents  = <<-EOF
    provider "aws" {
      region              = "${include.root.locals.env.aws_region}"
      allowed_account_ids = ["${include.root.locals.env.account_id}"]
      default_tags {
        tags = {
          Environment = "${include.root.locals.env.env_name}"
          Terraform   = "true"
        }
      }
    }

    data "aws_eks_cluster" "this" {
      name = var.environment.cluster_name
    }

    // The providers get their token from the AWS CLI when they connect, since a token from aws_eks_cluster_auth is
    // saved in the plan and expires 15 minutes later.
    locals {
      eks_token_args = [
        "eks", "get-token", "--output", "json",
        "--region", "${include.root.locals.env.aws_region}",
        "--cluster-name", var.environment.cluster_name,
      ]
    }

    provider "helm" {
      kubernetes = {
        host                   = data.aws_eks_cluster.this.endpoint
        cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
        exec = {
          api_version = "client.authentication.k8s.io/v1beta1"
          command     = "aws"
          args        = local.eks_token_args
        }
      }
    }

    provider "kubernetes" {
      host                   = data.aws_eks_cluster.this.endpoint
      cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
      exec {
        api_version = "client.authentication.k8s.io/v1beta1"
        command     = "aws"
        args        = local.eks_token_args
      }
    }

    provider "kubectl" {
      host                   = data.aws_eks_cluster.this.endpoint
      cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
      exec {
        api_version = "client.authentication.k8s.io/v1beta1"
        command     = "aws"
        args        = local.eks_token_args
      }
    }

    provider "onepassword" {
    }
  EOF
}

inputs = values
