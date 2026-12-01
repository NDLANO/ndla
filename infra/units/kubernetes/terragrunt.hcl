include "root" {
  path   = find_in_parent_folders("root.hcl")
  expose = true
}

terraform {
  source                   = "${dirname(find_in_parent_folders("root.hcl"))}//kubernetes"
  copy_terraform_lock_file = false
  exclude_from_copy        = ["local/**"]
}

# The providers are generated here rather than kept in the module, since local/kubernetes uses it as a child module.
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

    data "aws_eks_cluster_auth" "this" {
      name = var.environment.cluster_name
    }

    provider "helm" {
      kubernetes = {
        host                   = data.aws_eks_cluster.this.endpoint
        cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
        token                  = data.aws_eks_cluster_auth.this.token
      }
    }

    provider "kubernetes" {
      host                   = data.aws_eks_cluster.this.endpoint
      cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
      token                  = data.aws_eks_cluster_auth.this.token
    }

    provider "kubectl" {
      host                   = data.aws_eks_cluster.this.endpoint
      cluster_ca_certificate = base64decode(data.aws_eks_cluster.this.certificate_authority[0].data)
      token                  = data.aws_eks_cluster_auth.this.token
    }

    provider "onepassword" {
    }
  EOF
}

inputs = values
