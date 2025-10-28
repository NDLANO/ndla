terraform {
  required_version = ">= 1.11.3"
  backend "s3" {
    bucket              = "terraform-state-files.ndla"
    key                 = "kubernetes/prod-kubernetes-new-terraform.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    allowed_account_ids = ["950645517739"]
  }

  required_providers {
    kubectl = {
      source  = "alekc/kubectl"
      version = ">= 2.0.4"
    }
  }
}
