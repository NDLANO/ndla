terraform {
  required_providers {
    auth0 = {
      source  = "auth0/auth0"
      version = ">= 1.21.0"
    }

    aws = {
      source  = "hashicorp/aws"
      version = "5.92.0"
    }
  }
}

data "terraform_remote_state" "environment" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-environment.tfstate"
    region = "eu-central-1"
  }
}
