provider "aws" {
  region              = "eu-west-1"
  allowed_account_ids = [local.account_id]
  default_tags {
    tags = local.default_tags
  }
}

provider "aws" {
  alias               = "virginia"
  region              = "us-east-1"
  allowed_account_ids = [local.account_id]
  default_tags {
    tags = local.default_tags
  }
}

provider "aws" {
  alias               = "central_local"
  region              = "eu-central-1"
  allowed_account_ids = [local.account_id]
  default_tags {
    tags = {
      Environment = "local"
      Terraform   = "true"
    }
  }
}

provider "onepassword" {
  account = "knowit.1password.eu"
}
