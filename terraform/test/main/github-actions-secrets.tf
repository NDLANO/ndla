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

data "github_repository" "api-documentation" { full_name = "NDLANO/api-documentation" }
data "github_repository" "api-gateway" { full_name = "NDLANO/api-gateway" }
data "github_repository" "editorial-frontend" { full_name = "NDLANO/editorial-frontend" }
data "github_repository" "frontend-packages" { full_name = "NDLANO/frontend-packages" }
data "github_repository" "graphql-api" { full_name = "NDLANO/graphql-api" }
data "github_repository" "ndla-frontend" { full_name = "NDLANO/ndla-frontend" }
data "github_repository" "search-engine" { full_name = "NDLANO/search-engine" }
data "github_repository" "taxonomy-api" { full_name = "NDLANO/taxonomy-api" }
data "github_repository" "backend" { full_name = "NDLANO/backend" }
data "github_repository" "deploy" { full_name = "NDLANO/deploy" }
data "github_repository" "nodebb-plugin" { full_name = "NDLANO/nodebb-plugin-session-sharing-feide" }
data "github_repository" "nodebb-oauth-plugin" { full_name = "NDLANO/nodebb-plugin-feide-oauth" }

data "github_repositories" "statisk" {
  query           = "org:NDLANO statisk in:topic"
  include_repo_id = true
}

locals {
  knowit_repository_ids = [
    data.github_repository.api-documentation.repo_id,
    data.github_repository.api-gateway.repo_id,
    data.github_repository.editorial-frontend.repo_id,
    data.github_repository.frontend-packages.repo_id,
    data.github_repository.graphql-api.repo_id,
    data.github_repository.ndla-frontend.repo_id,
    data.github_repository.search-engine.repo_id,
    data.github_repository.taxonomy-api.repo_id,
    data.github_repository.backend.repo_id,
    data.github_repository.deploy.repo_id,
    data.github_repository.nodebb-plugin.repo_id,
    data.github_repository.nodebb-oauth-plugin.repo_id
  ]
  frontend_repository_ids = [
    data.github_repository.ndla-frontend.repo_id,
    data.github_repository.editorial-frontend.repo_id
  ]
  frontend_extended_repository_ids = [
    data.github_repository.ndla-frontend.repo_id,
    data.github_repository.editorial-frontend.repo_id,
    data.github_repository.frontend-packages.repo_id
  ]
}


data "onepassword_item" "ci_aws_credentials" {
  vault = local.onepassword_vault_id
  title = "CI_AWS_CLIENT"
}

resource "github_actions_organization_secret" "ndla_service_account_username" {
  secret_name             = "ONEPASSWORD_SERVICE_ACCOUNT_USERNAME"
  plaintext_value         = data.onepassword_item.onepassword-service-account.username
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ndla_service_account_password" {
  secret_name             = "ONEPASSWORD_SERVICE_ACCOUNT_PASSWORD"
  plaintext_value         = data.onepassword_item.onepassword-service-account.credential
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "op_service_account_token" {
  secret_name             = "OP_SERVICE_ACCOUNT_TOKEN"
  plaintext_value         = data.onepassword_item.onepassword-service-account.credential
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ci_aws_client_id" {
  secret_name             = "CI_AWS_CLIENT_ID"
  plaintext_value         = data.onepassword_item.ci_aws_credentials.username
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "ci_aws_client_id" {
  secret_name             = "CI_AWS_CLIENT_ID"
  plaintext_value         = data.onepassword_item.ci_aws_credentials.username
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "ci_aws_client_secret" {
  secret_name             = "CI_AWS_CLIENT_SECRET"
  plaintext_value         = data.onepassword_item.ci_aws_credentials.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "ci_aws_client_secret" {
  secret_name             = "CI_AWS_CLIENT_SECRET"
  plaintext_value         = data.onepassword_item.ci_aws_credentials.credential
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

data "onepassword_item" "ci_github_token" {
  vault = local.onepassword_vault_id
  title = "CI_GITHUB_TOKEN"
}

resource "github_actions_organization_secret" "ci_github_token" {
  secret_name             = "CI_GITHUB_TOKEN"
  plaintext_value         = data.onepassword_item.ci_github_token.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

data "onepassword_item" "sentry_auth_token" {
  vault = local.onepassword_vault_id
  title = "SENTRY_AUTH_TOKEN"
}

resource "github_actions_organization_secret" "sentry_token" {
  secret_name             = "SENTRY_AUTH_TOKEN"
  plaintext_value         = data.onepassword_item.sentry_auth_token.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_actions_organization_secret" "ci_gh_now_token" {
  secret_name      = "CI_NOW_GH_TOKEN"
  plaintext_value  = data.onepassword_item.ci_github_token.credential
  visibility       = "all"
  destroy_on_drift = false
}

resource "github_dependabot_organization_secret" "ci_gh_now_token" {
  secret_name     = "CI_NOW_GH_TOKEN"
  plaintext_value = data.onepassword_item.ci_github_token.credential
  visibility      = "all"
}

data "onepassword_item" "open_public_test_auth0_client" {
  vault = local.onepassword_vault_id
  title = "OPEN_PUBLIC_TEST_CLIENT"
}

resource "github_actions_organization_secret" "cypress_auth0_client_id" {
  secret_name             = "OPEN_PUBLIC_TEST_CLIENT_ID"
  plaintext_value         = data.onepassword_item.open_public_test_auth0_client.username
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.frontend_repository_ids
}

resource "github_actions_organization_secret" "cypress_auth0_client_secret" {
  secret_name             = "OPEN_PUBLIC_TEST_CLIENT_SECRET"
  plaintext_value         = data.onepassword_item.open_public_test_auth0_client.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.frontend_repository_ids
}

data "onepassword_item" "editorial_frontend_cypress_record_key" {
  vault = local.onepassword_vault_id
  title = "EDITORIAL_FRONTEND_CYPRESS_RECORD_KEY"
}

resource "github_actions_organization_secret" "editorial_frontend_cypress_record_key" {
  secret_name             = "EDITORIAL_FRONTEND_CYPRESS_RECORD_KEY"
  plaintext_value         = data.onepassword_item.editorial_frontend_cypress_record_key.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = [data.github_repository.editorial-frontend.repo_id]
}

data "onepassword_item" "ndla_frontend_cypress_record_key" {
  vault = local.onepassword_vault_id
  title = "NDLA_FRONTEND_CYPRESS_RECORD_KEY"
}

resource "github_actions_organization_secret" "ndla_frontend_cypress_record_key" {
  secret_name             = "NDLA_FRONTEND_CYPRESS_RECORD_KEY"
  plaintext_value         = data.onepassword_item.ndla_frontend_cypress_record_key.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = [data.github_repository.ndla-frontend.repo_id]
}

resource "github_actions_organization_secret" "ci_release_role" {
  secret_name      = "CI_RELEASE_ROLE"
  plaintext_value  = "arn:aws:iam::950645517739:role/releaseAccess"
  visibility       = "all"
  destroy_on_drift = false
}

data "onepassword_item" "dockerhub" {
  vault = local.onepassword_vault_id
  title = "DockerHubApiCredentials"
}

resource "github_actions_organization_secret" "docker_hub_username" {
  secret_name             = "DOCKER_HUB_USERNAME"
  plaintext_value         = data.onepassword_item.dockerhub.username
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "docker_hub_username" {
  secret_name             = "DOCKER_HUB_USERNAME"
  plaintext_value         = data.onepassword_item.dockerhub.username
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "docker_hub_password" {
  secret_name             = "DOCKER_HUB_PASSWORD"
  plaintext_value         = data.onepassword_item.dockerhub.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_dependabot_organization_secret" "docker_hub_password" {
  secret_name             = "DOCKER_HUB_PASSWORD"
  plaintext_value         = data.onepassword_item.dockerhub.credential
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_secret" "knowit-email" {
  secret_name      = "KNOWIT_EMAIL"
  visibility       = "all"
  plaintext_value  = "ndla@knowit.no"
  destroy_on_drift = false
}

resource "github_actions_organization_secret" "ndla_aws_ecr_repo" {
  secret_name      = "NDLA_AWS_ECR_REPO"
  visibility       = "all"
  plaintext_value  = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"
  destroy_on_drift = false
}

data "onepassword_item" "ndla_personal_client" {
  vault = local.onepassword_vault_id
  title = "NDLA_PERSONAL_CLIENT_ID"
}

resource "github_actions_organization_secret" "ndla_personal_client_id" {
  secret_name      = "NDLA_PERSONAL_CLIENT_ID"
  visibility       = "all"
  plaintext_value  = data.onepassword_item.ndla_personal_client.username
  destroy_on_drift = false
}

data "onepassword_item" "vercel_token" {
  vault = local.onepassword_vault_id
  title = "VERCEL_TOKEN"
}

resource "github_actions_organization_secret" "vercel_token" {
  secret_name             = "VERCEL_TOKEN"
  plaintext_value         = data.onepassword_item.vercel_token.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.frontend_extended_repository_ids
}

resource "github_dependabot_organization_secret" "vercel_token" {
  secret_name             = "VERCEL_TOKEN"
  plaintext_value         = data.onepassword_item.vercel_token.credential
  visibility              = "selected"
  selected_repository_ids = local.frontend_extended_repository_ids
}

data "onepassword_item" "npm_publish_token" {
  vault = local.onepassword_vault_id
  title = "NPM_PUBLISH_TOKEN"
}

resource "github_actions_organization_secret" "npm_publish_token" {
  secret_name             = "NPM_PUBLISH_TOKEN"
  plaintext_value         = data.onepassword_item.npm_publish_token.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

data "onepassword_item" "statisk_test_s3_credentials" {
  vault = local.onepassword_vault_id
  title = "STATISK_TEST_S3_CLIENT"
}

resource "github_actions_organization_secret" "statisk_test_s3_client_id" {
  secret_name             = "STATISK_TEST_S3_CLIENT_ID"
  plaintext_value         = data.onepassword_item.statisk_test_s3_credentials.username
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = data.github_repositories.statisk.repo_ids
}

resource "github_actions_organization_secret" "statisk_test_s3_client_secret" {
  secret_name             = "STATISK_TEST_S3_CLIENT_SECRET"
  plaintext_value         = data.onepassword_item.statisk_test_s3_credentials.credential
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = data.github_repositories.statisk.repo_ids
}


data "onepassword_item" "gpg_key" {
  vault = local.onepassword_vault_id
  title = "DEPLOY_BLACKBOX_GPG_KEY"
}

resource "github_actions_organization_secret" "DEPLOY_BLACKBOX_GPG_KEY_B64" {
  secret_name             = "DEPLOY_BLACKBOX_GPG_KEY_B64"
  plaintext_value         = base64encode(data.onepassword_item.gpg_key.note_value)
  visibility              = "selected"
  destroy_on_drift        = false
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "terraform-version" {
  variable_name           = "TERRAFORM_VERSION"
  value                   = "1.13.4"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "python-version" {
  variable_name           = "PYTHON_VERSION"
  value                   = "3.13"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "uv-version" {
  variable_name           = "UV_VERSION"
  value                   = "0.7.15"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "java-version" {
  variable_name           = "JAVA_VERSION"
  value                   = "25"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "kubectl-version" {
  variable_name           = "KUBECTL_VERSION"
  value                   = "1.32.3"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "aws-iam-authenticator-version" {
  variable_name           = "AWS_IAM_AUTHENTICATOR_VERSION"
  value                   = "0.7.2"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}

resource "github_actions_organization_variable" "helm-version" {
  variable_name           = "HELM_VERSION"
  value                   = "3.17.3"
  visibility              = "selected"
  selected_repository_ids = local.knowit_repository_ids
}
