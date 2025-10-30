terraform {
  required_version = "= 1.13.4"

  required_providers {
    kubectl = {
      source  = "alekc/kubectl"
      version = ">= 2.0.4"
    }
  }
}
