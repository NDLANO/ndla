language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    kubectl = {
      source = "alekc/kubectl"
    }
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}
