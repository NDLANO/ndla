resource "kubernetes_secret" "article-api-secret" {
  metadata {
    name = "article-api-secrets"
  }

  data = {
    BRIGHTCOVE_ACCOUNT_ID = local.BRIGHTCOVE_ACCOUNT_ID
    BRIGHTCOVE_PLAYER_ID  = local.BRIGHTCOVE_PLAYER_ID
  }
}
