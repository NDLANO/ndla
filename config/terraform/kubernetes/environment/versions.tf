
terraform {
  required_version = ">= 1.11.3"

  required_providers {

    aws = {
      source  = "hashicorp/aws"
      version = "5.92.0"
    }

    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "2.36.0"
    }

    helm = {
      source  = "hashicorp/helm"
      version = "2.17.0"
    }

    github = {
      source  = "integrations/github"
      version = "5.45.0"
    }

    kubectl = {
      source  = "alekc/kubectl"
      version = ">= 2.0.4"
    }

    auth0 = {
      source  = "auth0/auth0"
      version = ">= 1.21.0"
    }

  }
}
