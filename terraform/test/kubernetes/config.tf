terraform {
  required_version = "= 1.13.5"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/test-kubernetes-new-terraform.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["784120951859"]
  }

  required_providers {
    kubectl = {
      source = "alekc/kubectl"
    }
    onepassword = {
      source = "1Password/onepassword"
    }
  }
}
