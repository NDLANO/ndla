unit "account" {
  source = "../../catalog/units/account"
  path   = "account"

  values = local.account
}

unit "auth0" {
  source = "../../catalog/units/auth0"
  path   = "auth0"

  values = local.auth0
}

unit "dns" {
  source = "../../catalog/units/dns"
  path   = "dns"

  values = local.dns
}

unit "aws" {
  source = "../../catalog/units/aws"
  path   = "aws"

  values = local.aws
}

unit "kubernetes" {
  source = "../../catalog/units/kubernetes"
  path   = "kubernetes"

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
