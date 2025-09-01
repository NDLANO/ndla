data "terraform_remote_state" "environment" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/staging-environment.tfstate"
    region = "eu-central-1"
  }
}

locals {
  environment = data.terraform_remote_state.environment.outputs.all
}