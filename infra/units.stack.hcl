unit "auth0" {
  source                  = "../units/auth0"
  path                    = "auth0"
  no_dot_terragrunt_stack = true

  values = local.auth0
}

unit "main" {
  source                  = "../units/main"
  path                    = "main"
  no_dot_terragrunt_stack = true

  values = local.main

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
  source                  = "../units/kubernetes"
  path                    = "kubernetes"
  no_dot_terragrunt_stack = true

  values = local.kubernetes

  autoinclude {
    dependency "main" {
      config_path = unit.main.path

      mock_outputs = {
        cluster_name = "mock"
      }
      mock_outputs_allowed_terraform_commands = ["init", "validate"]
    }

    inputs = {
      # Falls back to the single "all" output that main had before infra/roots was removed, until main is applied.
      environment = try(dependency.main.outputs.all, dependency.main.outputs)
    }
  }
}
