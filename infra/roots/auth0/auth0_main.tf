language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  backend "s3" {}

  required_providers {
    auth0 = {
      source  = "auth0/auth0"
      version = "1.49.0"
    }
    onepassword = {
      source  = "1Password/onepassword"
      version = "3.3.1"
    }
  }
}

module "auth0" {
  source   = "../../auth0"
  env_name = var.env_name
}
