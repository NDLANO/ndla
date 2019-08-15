terraform {
  required_version = "= 0.12.3"
  backend "s3" {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/brukertest-terraform.tfstate"
    region  = "eu-central-1"
    encrypt = true
  }
}
