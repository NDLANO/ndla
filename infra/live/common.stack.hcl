unit "account" {
  source                  = "../../catalog/units/account"
  path                    = "account"
  no_dot_terragrunt_stack = true

  values = local.account
}

unit "auth0" {
  source                  = "../../catalog/units/auth0"
  path                    = "auth0"
  no_dot_terragrunt_stack = true

  values = local.auth0
}

unit "aws" {
  source                  = "../../catalog/units/aws"
  path                    = "aws"
  no_dot_terragrunt_stack = true

  values = local.aws

  autoinclude {
    dependency "auth0" {
      config_path = unit.auth0.path

      mock_outputs = {
        auth0_custom_domain_record = "mock.auth0.com"
      }
      mock_outputs_allowed_terraform_commands = ["init", "validate"]
    }

    inputs = {
      auth0_custom_domain_record = dependency.auth0.outputs.auth0_custom_domain_record
    }
  }
}

unit "kubernetes" {
  source                  = "../../catalog/units/kubernetes"
  path                    = "kubernetes"
  no_dot_terragrunt_stack = true

  values = local.kubernetes

  autoinclude {
    dependency "aws" {
      config_path = unit.aws.path

      mock_outputs = {
        cluster_name = "mock"
      }
      mock_outputs_allowed_terraform_commands = ["init", "validate"]
    }

    inputs = {
      environment = dependency.aws.outputs
    }
  }
}
