data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

locals {
  onepassword_vault_id = data.onepassword_vault.ndla-vault.uuid

  # The "ndlaknowit's projects" team
  team_id = "team_W1U9glaaUGHS1E9vQkUkoKgu"

  all_targets = ["development", "preview", "production"]
}

data "onepassword_item" "vercel_token" {
  vault = local.onepassword_vault_id
  title = "VERCEL_TOKEN"
}

data "vercel_project" "project" {
  for_each = local.env_vars
  name     = each.key
}

# The Vercel deployments run against the test environment, so they use the test credentials.
data "onepassword_item" "feide_client" {
  vault = local.onepassword_vault_id
  title = "feide-client-test"
}

data "onepassword_item" "feide_relay_secret" {
  vault = local.onepassword_vault_id
  title = "feide-relay-secret"
}

data "onepassword_item" "auth0_ed_client" {
  vault = local.onepassword_vault_id
  title = "auth0-editorial-frontend-test"
}

data "onepassword_item" "auth0_personal_client" {
  vault = local.onepassword_vault_id
  title = "auth0-personal-client-test"
}

data "onepassword_item" "matomo_api_token" {
  vault = local.onepassword_vault_id
  title = "matomo-api-token-test"
}

data "onepassword_item" "ntb_token" {
  vault = local.onepassword_vault_id
  title = "ntb-token"
}

data "onepassword_item" "brightcove_api_credentials" {
  vault = local.onepassword_vault_id
  title = "BRIGHTCOVE_API_CLIENT"
}

data "onepassword_item" "ndla_ai_credentials" {
  vault = local.onepassword_vault_id
  title = "NDLA_AI_SECRET"
}

locals {
  # Environment variables per project, keyed by a name unique within the project.
  # `key` defaults to that name, `target` to all environments and `sensitive` to false.
  # Sensitive variables can't be read back from Vercel, and can't target development.
  env_vars = {
    "ndla-frontend" = {
      NDLA_ENVIRONMENT         = { value = "test" }
      AUTOLOGIN_COOKIE_ENABLED = { value = "true" }
      FEIDE_DOMAIN             = { value = "vercel.app" }
      FEIDE_CLIENT_ID          = { value = data.onepassword_item.feide_client.username }
      FEIDE_RELAY_SECRET_PREVIEW = {
        key       = "FEIDE_RELAY_SECRET"
        value     = data.onepassword_item.feide_relay_secret.credential
        target    = ["preview"]
        sensitive = true
      }
      FEIDE_RELAY_SECRET_PRODUCTION = {
        key       = "FEIDE_RELAY_SECRET"
        value     = data.onepassword_item.feide_relay_secret.credential
        target    = ["production"]
        sensitive = true
      }
    }

    "editorial-frontend" = {
      MATOMO_SITE_ID                 = { value = "2" }
      MATOMO_API_TOKEN               = { value = data.onepassword_item.matomo_api_token.credential }
      NTB_TOKEN                      = { value = data.onepassword_item.ntb_token.credential }
      NDLA_EDITORIAL_CLIENT_ID       = { value = data.onepassword_item.auth0_ed_client.username }
      NDLA_EDITORIAL_CLIENT_SECRET   = { value = data.onepassword_item.auth0_ed_client.credential }
      NDLA_PERSONAL_CLIENT_ID        = { value = data.onepassword_item.auth0_personal_client.username }
      BRIGHTCOVE_ACCOUNT_ID          = { value = "4806596774001" }
      BRIGHTCOVE_PLAYER_ID           = { value = "BkLm8fT" }
      BRIGHTCOVE_PLAYER_ED_ID        = { value = "10TpUPqB5" }
      BRIGHTCOVE_PLAYER_COPYRIGHT_ID = { value = "wWQ015NyI" }
      BRIGHTCOVE_PLAYER_360_ID       = { value = "oB5bDFv99", target = ["preview"] }
      BRIGHTCOVE_API_CLIENT_ID       = { value = data.onepassword_item.brightcove_api_credentials.username }
      BRIGHTCOVE_API_CLIENT_SECRET   = { value = data.onepassword_item.brightcove_api_credentials.credential }
      TRANSCRIBE_FILE_S3_BUCKET      = { value = "test.transcribe.ndla" }
      AWS_ACCESS_KEY_ID              = { value = data.onepassword_item.ndla_ai_credentials.username }
      AWS_SECRET_ACCESS_KEY          = { value = data.onepassword_item.ndla_ai_credentials.credential }
      NDLA_AI_MODEL_ID               = { value = "anthropic.claude-haiku-4-5-20251001-v1:0" }
      NDLA_AI_MODEL_REGION           = { value = "eu-west-1" }
    }
  }

  env_var_list = merge([
    for project, vars in local.env_vars : {
      for name, v in vars : "${project}/${name}" => {
        project   = project
        key       = try(v.key, name)
        value     = v.value
        target    = try(v.target, local.all_targets)
        sensitive = try(v.sensitive, false)
      }
    }
  ]...)
}

resource "vercel_project_environment_variable" "env" {
  for_each = local.env_var_list

  project_id = data.vercel_project.project[each.value.project].id
  key        = each.value.key
  value      = each.value.value
  target     = each.value.target
  sensitive  = each.value.sensitive
}
