provider "aws" {
  region              = "eu-west-1"
  allowed_account_ids = [local.account_id]
  default_tags {
    tags = local.default_tags
  }
}

// us-east-1 provider needed to create certificates since CloudFront requires certs to be located in this region
provider "aws" {
  alias               = "virginia"
  region              = "us-east-1"
  allowed_account_ids = [local.account_id]
  default_tags {
    tags = local.default_tags
  }
}

provider "onepassword" {
  account = "knowit.1password.eu"
}
