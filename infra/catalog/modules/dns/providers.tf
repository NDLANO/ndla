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

// DNSSEC signing keys and CloudFront certificates must be in us-east-1
provider "aws" {
  alias               = "virginia"
  region              = "us-east-1"
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Environment = var.env_name
      Terraform   = "true"
    }
  }
}

// Required by the cloudfront_distribution module, though only its WAF uses it
provider "onepassword" {
}
