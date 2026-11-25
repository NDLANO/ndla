language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  backend "s3" {}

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
