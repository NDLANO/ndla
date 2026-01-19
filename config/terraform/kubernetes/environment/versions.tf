terraform {
  required_version = "= 1.13.4"

  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = "~> 6.0"
      configuration_aliases = [aws.virginia]
    }

    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "2.38.0"
    }

    helm = {
      source  = "hashicorp/helm"
      version = "3.0.2"
    }

    github = {
      source  = "integrations/github"
      version = "6.7.1"
    }

    kubectl = {
      source  = "alekc/kubectl"
      version = ">= 2.1.3"
    }

    onepassword = {
      source  = "1Password/onepassword"
      version = "2.2.0"
    }
  }
}
