terraform {
  required_version = "= 1.13.5"

  required_providers {
    kubectl = {
      source = "alekc/kubectl"
    }
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}
