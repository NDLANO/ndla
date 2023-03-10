data "terraform_remote_state" "kubernetes" {
  backend = "s3"

  config = {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/staging-environment.tfstate"
    region  = "eu-central-1"
  }
}