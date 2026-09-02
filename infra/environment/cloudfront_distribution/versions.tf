terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      configuration_aliases = [aws.virginia]
    }

    onepassword = {
      source = "1Password/onepassword"
    }
  }
}
