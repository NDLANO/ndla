locals {
  default_tags = {
    Environment = var.env_name
    Terraform   = "true"
  }
}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = local.default_tags
  }
}

// us-east-1 provider needed to create certificates since CloudFront requires certs to be located in this region
provider "aws" {
  alias               = "virginia"
  region              = "us-east-1"
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = local.default_tags
  }
}

provider "onepassword" {

}
