terraform {
  required_version = "= 1.13.5"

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
