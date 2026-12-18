

data "onepassword_item" "auth0_management_credentials" {
  vault = var.onepassword_vault_uuid
  title = "Auth0 Management Client - ${local.lookup_env}"
}

resource "kubernetes_secret" "draft-api-secret" {
  metadata {
    name = "draft-api-secrets"
  }

  data = {
    BRIGHTCOVE_ACCOUNT_ID          = local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID           = local.BRIGHTCOVE_PLAYER_ID
    AUTH0_MANAGEMENT_CLIENT_ID     = data.onepassword_item.auth0_management_credentials.username
    AUTH0_MANAGEMENT_CLIENT_SECRET = data.onepassword_item.auth0_management_credentials.credential
  }
}
