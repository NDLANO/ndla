provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Environment = var.env_name
      Terraform   = "true"
    }
  }
}

provider "aws" {
  alias               = "central_local"
  region              = "eu-central-1"
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Environment = "local"
      Terraform   = "true"
    }
  }
}
