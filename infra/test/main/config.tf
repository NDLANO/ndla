terraform {
  required_version = "= 1.13.5"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/test-environment.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["784120951859"]
  }

  required_providers {
    aws = {
      source = "hashicorp/aws"
    }
    onepassword = {
      source = "1Password/onepassword"
    }
    github = {
      source  = "integrations/github"
      version = "6.7.1"
    }
  }
}
