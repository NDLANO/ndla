provider "github" {
  owner = "NDLANO"
  app_auth {
    # App ID can be found here: https://github.com/organizations/NDLANO/settings/apps/ndla-terraform
    id = "149847"
    # Installation ID can be found under installed github apps in the organization: https://github.com/organizations/NDLANO/settings/installations/20527474
    installation_id = "20527474"
    pem_file        = data.onepassword_item.ndla-terraform-private-key.private_key
  }
}

data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

data "onepassword_item" "ndla-terraform-private-key" {
  vault = local.onepassword_vault_id
  title = "ndla-terraform-private-key.pem"
}

data "onepassword_item" "onepassword-service-account" {
  vault = local.onepassword_vault_id
  title = "svc-320-NDLA"
}

locals {
  onepassword_vault_id = data.onepassword_vault.ndla-vault.uuid
}

data "github_repository" "ndla" { full_name = "NDLANO/ndla" }
data "github_repository" "api-documentation" { full_name = "NDLANO/api-documentation" }
data "github_repository" "search-engine" { full_name = "NDLANO/search-engine" }
data "github_repository" "deploy" { full_name = "NDLANO/deploy" }
data "github_repository" "nodebb-plugin" { full_name = "NDLANO/nodebb-plugin-session-sharing-feide" }
data "github_repository" "nodebb-oauth-plugin" { full_name = "NDLANO/nodebb-plugin-feide-oauth" }
data "github_repository" "upptime" { full_name = "NDLANO/oppetid" }

data "github_repositories" "statisk" {
  query           = "org:NDLANO statisk in:topic"
  include_repo_id = true
}

locals {
  knowit_repository_ids = [
    data.github_repository.ndla.repo_id,
    data.github_repository.api-documentation.repo_id,
    data.github_repository.search-engine.repo_id,
    data.github_repository.deploy.repo_id,
    data.github_repository.nodebb-plugin.repo_id,
    data.github_repository.nodebb-oauth-plugin.repo_id
  ]
  frontend_repository_ids = [
    data.github_repository.ndla.repo_id,
  ]
}


data "onepassword_item" "ci_aws_credentials" {
  vault = local.onepassword_vault_id
  title = "CI_AWS_CLIENT"
}

resource "github_actions_organization_secret" "ndla_service_account_username" {
  secret_name = "ONEPASSWORD_SERVICE_ACCOUNT_USERNAME"
  value       = data.onepassword_item.onepassword-service-account.username
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "ndla_service_account_username" {
  secret_name             = github_actions_organization_secret.ndla_service_account_username.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ndla_service_account_password" {
  secret_name = "ONEPASSWORD_SERVICE_ACCOUNT_PASSWORD"
  value       = data.onepassword_item.onepassword-service-account.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "ndla_service_account_password" {
  secret_name             = github_actions_organization_secret.ndla_service_account_password.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "op_service_account_token" {
  secret_name = "OP_SERVICE_ACCOUNT_TOKEN"
  value       = data.onepassword_item.onepassword-service-account.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "op_service_account_token" {
  secret_name             = github_actions_organization_secret.op_service_account_token.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ci_aws_client_id" {
  secret_name = "CI_AWS_CLIENT_ID"
  value       = data.onepassword_item.ci_aws_credentials.username
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "ci_aws_client_id" {
  secret_name             = github_actions_organization_secret.ci_aws_client_id.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "ci_aws_client_id" {
  secret_name = "CI_AWS_CLIENT_ID"
  value       = data.onepassword_item.ci_aws_credentials.username
  visibility  = "selected"
}
resource "github_dependabot_organization_secret_repositories" "ci_aws_client_id" {
  secret_name             = github_actions_organization_secret.ci_aws_client_id.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ci_aws_client_secret" {
  secret_name = "CI_AWS_CLIENT_SECRET"
  value       = data.onepassword_item.ci_aws_credentials.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "ci_aws_client_secret" {
  secret_name             = github_actions_organization_secret.ci_aws_client_secret.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "ci_aws_client_secret" {
  secret_name = "CI_AWS_CLIENT_SECRET"
  value       = data.onepassword_item.ci_aws_credentials.credential
  visibility  = "selected"
}
resource "github_dependabot_organization_secret_repositories" "ci_aws_client_secret" {
  secret_name             = github_dependabot_organization_secret.ci_aws_client_secret.secret_name
  selected_repository_ids = local.knowit_repository_ids
}


data "onepassword_item" "ci_github_token" {
  vault = local.onepassword_vault_id
  title = "CI_GITHUB_TOKEN"
}

resource "github_actions_organization_secret" "ci_github_token" {
  secret_name = "CI_GITHUB_TOKEN"
  value       = data.onepassword_item.ci_github_token.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "ci_github_token" {
  secret_name             = github_actions_organization_secret.ci_github_token.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

data "onepassword_item" "sentry_auth_token" {
  vault = local.onepassword_vault_id
  title = "SENTRY_AUTH_TOKEN"
}

resource "github_actions_organization_secret" "sentry_token" {
  secret_name = "SENTRY_AUTH_TOKEN"
  value       = data.onepassword_item.sentry_auth_token.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "sentry_token" {
  secret_name             = github_actions_organization_secret.sentry_token.secret_name
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_actions_organization_secret" "ci_gh_now_token" {
  secret_name = "CI_NOW_GH_TOKEN"
  value       = data.onepassword_item.ci_github_token.credential
  visibility  = "all"
}

resource "github_dependabot_organization_secret" "ci_gh_now_token" {
  secret_name = "CI_NOW_GH_TOKEN"
  value       = data.onepassword_item.ci_github_token.credential
  visibility  = "all"
}

data "onepassword_item" "open_public_test_auth0_client" {
  vault = local.onepassword_vault_id
  title = "OPEN_PUBLIC_TEST_CLIENT"
}

resource "github_actions_organization_secret" "cypress_auth0_client_id" {
  secret_name = "OPEN_PUBLIC_TEST_CLIENT_ID"
  value       = data.onepassword_item.open_public_test_auth0_client.username
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "cypress_auth0_client_id" {
  secret_name             = github_actions_organization_secret.cypress_auth0_client_id.secret_name
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_actions_organization_secret" "cypress_auth0_client_secret" {
  secret_name = "OPEN_PUBLIC_TEST_CLIENT_SECRET"
  value       = data.onepassword_item.open_public_test_auth0_client.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "cypress_auth0_client_secret" {
  secret_name             = github_actions_organization_secret.cypress_auth0_client_secret.secret_name
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_actions_organization_secret" "ci_release_role" {
  secret_name = "CI_RELEASE_ROLE"
  value       = "arn:aws:iam::950645517739:role/releaseAccess"
  visibility  = "all"
}

data "onepassword_item" "dockerhub" {
  vault = local.onepassword_vault_id
  title = "DockerHubApiCredentials"
}

resource "github_actions_organization_secret" "docker_hub_username" {
  secret_name = "DOCKER_HUB_USERNAME"
  value       = data.onepassword_item.dockerhub.username
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "docker_hub_username" {
  secret_name             = github_actions_organization_secret.docker_hub_username.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "docker_hub_username" {
  secret_name = "DOCKER_HUB_USERNAME"
  value       = data.onepassword_item.dockerhub.username
  visibility  = "selected"
}
resource "github_dependabot_organization_secret_repositories" "docker_hub_username" {
  secret_name             = github_actions_organization_secret.docker_hub_username.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "docker_hub_password" {
  secret_name = "DOCKER_HUB_PASSWORD"
  value       = data.onepassword_item.dockerhub.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "docker_hub_password" {
  secret_name             = github_actions_organization_secret.docker_hub_password.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "docker_hub_password" {
  secret_name = "DOCKER_HUB_PASSWORD"
  value       = data.onepassword_item.dockerhub.credential
  visibility  = "selected"
}
resource "github_dependabot_organization_secret_repositories" "docker_hub_password" {
  secret_name             = github_dependabot_organization_secret.docker_hub_password.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "knowit-email" {
  secret_name = "KNOWIT_EMAIL"
  visibility  = "all"
  value       = "ndla@knowit.no"
}

resource "github_actions_organization_secret" "ndla_aws_ecr_repo" {
  secret_name = "NDLA_AWS_ECR_REPO"
  visibility  = "all"
  value       = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"
}

data "onepassword_item" "ndla_personal_client" {
  vault = local.onepassword_vault_id
  title = "NDLA_PERSONAL_CLIENT_ID"
}

resource "github_actions_organization_secret" "ndla_personal_client_id" {
  secret_name = "NDLA_PERSONAL_CLIENT_ID"
  visibility  = "all"
  value       = data.onepassword_item.ndla_personal_client.username
}

data "onepassword_item" "vercel_token" {
  vault = local.onepassword_vault_id
  title = "VERCEL_TOKEN"
}

resource "github_actions_organization_secret" "vercel_token" {
  secret_name = "VERCEL_TOKEN"
  value       = data.onepassword_item.vercel_token.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "vercel_token" {
  secret_name             = github_actions_organization_secret.vercel_token.secret_name
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_dependabot_organization_secret" "vercel_token" {
  secret_name = "VERCEL_TOKEN"
  value       = data.onepassword_item.vercel_token.credential
  visibility  = "selected"
}
resource "github_dependabot_organization_secret_repositories" "vercel_token" {
  secret_name             = github_dependabot_organization_secret.vercel_token.secret_name
  selected_repository_ids = local.frontend_repository_ids
}

data "onepassword_item" "npm_publish_token" {
  vault = local.onepassword_vault_id
  title = "NPM_PUBLISH_TOKEN"
}

resource "github_actions_organization_secret" "npm_publish_token" {
  secret_name = "NPM_PUBLISH_TOKEN"
  value       = data.onepassword_item.npm_publish_token.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "npm_publish_token" {
  secret_name             = github_actions_organization_secret.npm_publish_token.secret_name
  selected_repository_ids = local.knowit_repository_ids
}

data "onepassword_item" "statisk_test_s3_credentials" {
  vault = local.onepassword_vault_id
  title = "STATISK_TEST_S3_CLIENT"
}

resource "github_actions_organization_secret" "statisk_test_s3_client_id" {
  secret_name = "STATISK_TEST_S3_CLIENT_ID"
  value       = data.onepassword_item.statisk_test_s3_credentials.username
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "statisk_test_s3_client_id" {
  secret_name             = github_actions_organization_secret.statisk_test_s3_client_id.secret_name
  selected_repository_ids = data.github_repositories.statisk.repo_ids
}

resource "github_actions_organization_secret" "statisk_test_s3_client_secret" {
  secret_name = "STATISK_TEST_S3_CLIENT_SECRET"
  value       = data.onepassword_item.statisk_test_s3_credentials.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "statisk_test_s3_client_secret" {
  secret_name             = github_actions_organization_secret.statisk_test_s3_client_secret.secret_name
  selected_repository_ids = data.github_repositories.statisk.repo_ids
}

data "onepassword_item" "upptime_bot_token" {
  vault = local.onepassword_vault_id
  title = "upptime-bot-token"
}

resource "github_actions_organization_secret" "upptime_token" {
  secret_name = "UPPTIME_BOT_TOKEN"
  value       = data.onepassword_item.upptime_bot_token.credential
  visibility  = "selected"
}
resource "github_actions_organization_secret_repositories" "upptime_token" {
  secret_name             = github_actions_organization_secret.upptime_token.secret_name
  selected_repository_ids = [data.github_repository.upptime.repo_id]
}
