language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/prod-environment.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["950645517739"]
  }

  required_providers {
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}
