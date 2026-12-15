resource "kubernetes_secret" "graphql-api-secret" {
  metadata {
    name = "graphql-api-secrets"
  }

  data = {
    BRIGHTCOVE_ACCOUNT_ID        = local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID         = local.BRIGHTCOVE_PLAYER_ID
    BRIGHTCOVE_API_CLIENT_ID     = data.onepassword_item.brightcove_api_credentials.username
    BRIGHTCOVE_API_CLIENT_SECRET = data.onepassword_item.brightcove_api_credentials.credential
    NDLA_GOOGLE_API_KEY          = data.onepassword_item.google_api_credentials.credential
    UPTIME_API_TOKEN             = data.onepassword_item.uptime_api_token.credential
  }
}
