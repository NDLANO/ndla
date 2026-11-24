language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
    }

    kubernetes = {
      source = "hashicorp/kubernetes"
    }

    helm = {
      source = "hashicorp/helm"
    }

    kubectl = {
      source = "alekc/kubectl"
    }

    onepassword = {
      source = "1Password/onepassword"
    }

    docker = {
      source = "kreuzwerker/docker"
    }
  }
}
