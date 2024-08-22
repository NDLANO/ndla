
terraform {
  required_version = ">= 1.9.2"

  required_providers {

    aws = {
      source  = "hashicorp/aws"
      version = "5.63.1"
    }

    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "2.14.0"
    }

    helm = {
      source  = "hashicorp/helm"
      version = "2.7.1"
    }

    github = {
      source  = "integrations/github"
      version = "5.4.0"
    }

    kubectl = {
      source  = "alekc/kubectl"
      version = ">= 2.0.4"
    }

  }
}
