provider "github" {
  owner = "NDLANO"
  app_auth {
    id              = "149847"
    installation_id = "20527474"
    pem_file        = data.onepassword_item.ndla-terraform-private-key.private_key
  }
}

data "onepassword_item" "ndla-terraform-private-key" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "ndla-terraform-private-key.pem"
}

removed {
  from = github_actions_organization_secret.ndla_service_account_username
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.ndla_service_account_username
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ndla_service_account_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.ndla_service_account_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.op_service_account_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.op_service_account_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ci_aws_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.ci_aws_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ci_aws_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.ci_aws_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ci_github_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.ci_github_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.sentry_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.sentry_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.cypress_auth0_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.cypress_auth0_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.cypress_auth0_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.cypress_auth0_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ci_release_role
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.docker_hub_username
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.docker_hub_username
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.docker_hub_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.docker_hub_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.knowit-email
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ndla_aws_ecr_repo
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.ndla_personal_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.vercel_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.vercel_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.npm_publish_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.npm_publish_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.statisk_test_s3_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.statisk_test_s3_client_id
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.statisk_test_s3_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.statisk_test_s3_client_secret
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret.upptime_token
  lifecycle {
    destroy = false
  }
}

removed {
  from = github_actions_organization_secret_repositories.upptime_token
  lifecycle {
    destroy = false
  }
}
