terraform {
  required_version = "= 1.13.5"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/staging-kubernetes-new-terraform.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["360689109834"]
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
