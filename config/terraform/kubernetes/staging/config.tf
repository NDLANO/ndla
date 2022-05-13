terraform {
  required_version = "= 1.0.6"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/staging-terraform.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}

