data "terraform_remote_state" "matomo" {
  backend = "s3"

  config = {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/${var.env_name}-terraform.tfstate"
    region  = "eu-central-1"
  }
}