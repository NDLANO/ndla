language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/staging-auth0.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["360689109834"]
  }

  required_providers {
    auth0 = {
      source = "auth0/auth0"
    }
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}

module "auth0" {
  source   = "../../auth0"
  env_name = "staging"
}
