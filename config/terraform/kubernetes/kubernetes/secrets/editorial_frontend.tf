data "onepassword_item" "auth0_ed_client" {
  vault = var.onepassword_vault_uuid
  title = "auth0-editorial-frontend-${local.lookup_env}"
}

data "onepassword_item" "auth0_personal_client" {
  vault = var.onepassword_vault_uuid
  title = "auth0-personal-client-${local.lookup_env}"
}

data "onepassword_item" "matomo_api_token" {
  vault = var.onepassword_vault_uuid
  title = "matomo-api-token-${local.lookup_env}"
}

data "onepassword_item" "ndkm" {
  vault = var.onepassword_vault_uuid
  title = "ndkm-user-${local.lookup_env}"
}

locals {
  ed_env_data = {
    test = {
      MATOMO_SITE_ID  = "2"
      H5PMETA_ENABLED = "true"
    }
    staging = {
      MATOMO_SITE_ID = "3"
    }
    prod = {
      MATOMO_SITE_ID = "3"
    }
  }[local.lookup_env]

}

resource "kubernetes_secret" "editorial-frontend-secret" {
  metadata {
    name = "editorial-frontend-secrets"
  }

  data = merge({
    BRIGHTCOVE_API_CLIENT_ID : data.onepassword_item.brightcove_api_credentials.username
    BRIGHTCOVE_API_CLIENT_SECRET : data.onepassword_item.brightcove_api_credentials.credential
    BRIGHTCOVE_ACCOUNT_ID : local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID : local.BRIGHTCOVE_PLAYER_ID
    BRIGHTCOVE_PLAYER_ED_ID : local.BRIGHTCOVE_PLAYER_ED_ID
    BRIGHTCOVE_PLAYER_360_ID : local.BRIGHTCOVE_PLAYER_360_ID
    BRIGHTCOVE_PLAYER_COPYRIGHT_ID : local.BRIGHTCOVE_PLAYER_COPYRIGHT_ID
    LOGGLY_API_KEY : local.LOGGLY_API_KEY
    NDLA_EDITORIAL_CLIENT_ID     = data.onepassword_item.auth0_ed_client.username
    NDLA_EDITORIAL_CLIENT_SECRET = data.onepassword_item.auth0_ed_client.credential
    NDLA_PERSONAL_CLIENT_ID      = data.onepassword_item.auth0_personal_client.username
    MATOMO_API_TOKEN             = data.onepassword_item.matomo_api_token.credential
    NDKM_USER                    = data.onepassword_item.ndkm.username
    NDKM_TOKEN                   = data.onepassword_item.ndkm.credential
  }, local.ed_env_data)
}
