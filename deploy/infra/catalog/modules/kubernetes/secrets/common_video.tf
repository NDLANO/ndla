resource "kubernetes_secret" "common-video-secret" {
  metadata {
    name = "common-video-secrets"
  }

  data = {
    BRIGHTCOVE_API_CLIENT_ID : data.onepassword_item.brightcove_api_credentials.username
    BRIGHTCOVE_API_CLIENT_SECRET : data.onepassword_item.brightcove_api_credentials.credential
    BRIGHTCOVE_ACCOUNT_ID : local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID : local.BRIGHTCOVE_PLAYER_ID
    BRIGHTCOVE_PLAYER_ED_ID : local.BRIGHTCOVE_PLAYER_ED_ID
    BRIGHTCOVE_PLAYER_360_ID : local.BRIGHTCOVE_PLAYER_360_ID
    BRIGHTCOVE_PLAYER_COPYRIGHT_ID : local.BRIGHTCOVE_PLAYER_COPYRIGHT_ID
  }
}
