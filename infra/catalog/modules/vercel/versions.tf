language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    onepassword = {
      source  = "1Password/onepassword"
      version = "3.3.1"
    }
    vercel = {
      source  = "vercel/vercel"
      version = "5.30.1"
    }
  }
}
