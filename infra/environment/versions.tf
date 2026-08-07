language {
  compatible_with {
    opentofu = "~> 1.12.0"
  }
}

terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = "6.53.0"
      configuration_aliases = [aws.virginia]
    }

    onepassword = {
      source  = "1Password/onepassword"
      version = "3.3.1"
    }
  }
}
