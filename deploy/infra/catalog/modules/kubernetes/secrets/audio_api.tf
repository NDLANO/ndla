data "onepassword_item" "brightcove_api_credentials" {
  vault = var.onepassword_vault_uuid
  title = "BRIGHTCOVE_API_CLIENT"
}

resource "kubernetes_secret" "audio-api-secret" {
  metadata {
    name = "audio-api-secrets"
  }

  data = {
    BRIGHTCOVE_ACCOUNT_ID        = local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID         = local.BRIGHTCOVE_PLAYER_ID
    BRIGHTCOVE_API_CLIENT_ID     = data.onepassword_item.brightcove_api_credentials.username
    BRIGHTCOVE_API_CLIENT_SECRET = data.onepassword_item.brightcove_api_credentials.credential
  }
}
