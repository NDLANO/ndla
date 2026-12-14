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

unit "platform" {
  source = "../../catalog/units/platform"
  path   = "platform"

  values = local.platform

  autoinclude {
    dependency "aws" {
      config_path = unit.aws.path

      mock_outputs = {
        cluster_name                      = "mock"
        kubernetes_provider_info_cluster  = { host = "https://mock" }
        kubernetes_version                = "1.0"
        vpc_id                            = "mock"
        cluster_node_subnet_ids           = ["mock"]
        karpenter_interruption_queue      = "mock"
        karpenter_controller_iam_role_arn = "mock"
      }
      mock_outputs_allowed_terraform_commands = ["init", "validate"]
    }

    inputs = {
      cluster_name                      = dependency.aws.outputs.cluster_name
      cluster_endpoint                  = dependency.aws.outputs.kubernetes_provider_info_cluster.host
      kubernetes_version                = dependency.aws.outputs.kubernetes_version
      vpc_id                            = dependency.aws.outputs.vpc_id
      cluster_node_subnet_ids           = dependency.aws.outputs.cluster_node_subnet_ids
      karpenter_interruption_queue      = dependency.aws.outputs.karpenter_interruption_queue
      karpenter_controller_iam_role_arn = dependency.aws.outputs.karpenter_controller_iam_role_arn
    }
  }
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

    dependency "platform" {
      config_path = unit.platform.path

      mock_outputs = {
        kgateway = {
          namespace             = "mock"
          edge_gateway_name     = "mock"
          internal_gateway_name = "mock"
          jwt_sub_header        = "mock"
        }
      }
      mock_outputs_allowed_terraform_commands = ["init", "validate"]
    }

    inputs = {
      environment = dependency.aws.outputs
      kgateway    = dependency.platform.outputs.kgateway
    }
  }
}
