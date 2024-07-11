terraform {
  required_version = "= 1.9.2"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/staging-environment.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}

