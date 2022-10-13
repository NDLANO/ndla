
terraform {
  required_version = ">= 1.3.2"

  required_providers {

    aws = {
      source  = "hashicorp/aws"
      version = "4.34.0"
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
      version = "4.16.0"
    }

  }
}
