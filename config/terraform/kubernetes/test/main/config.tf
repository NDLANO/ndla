terraform {
  required_version = "= 1.13.4"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/test-environment.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["784120951859"]
  }

  required_providers {
    onepassword = {
      source = "1password/onepassword"
    }

    github = {
      source = "integrations/github"
    }
  }
}
