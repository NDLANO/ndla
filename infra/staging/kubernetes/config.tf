language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/staging-kubernetes-new-terraform.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = [local.account_id]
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
