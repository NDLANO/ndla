terraform {
  required_providers {
    auth0 = {
      source  = "auth0/auth0"
      version = ">= 1.25.0"
    }

    onepassword = {
      source  = "1Password/onepassword"
      version = "3.1.2"
    }
  }
}
