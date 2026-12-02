language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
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
