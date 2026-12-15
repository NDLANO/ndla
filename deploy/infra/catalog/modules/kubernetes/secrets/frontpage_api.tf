data "onepassword_item" "frontpage_matomo_api_token" {
  vault = var.onepassword_vault_uuid
  title = "frontpage-api-matomo-token"
}

resource "kubernetes_secret_v1" "frontpage_api_matomo_secrets" {
  metadata {
    name      = "frontpage-api-matomo-secrets"
    namespace = "default"
  }

  data = {
    MATOMO_URL = "https://tall.ndla.no"
    MATOMO_SITE_ID = {
      local   = "1"
      test    = "1"
      staging = "2"
      prod    = "3"
    }[var.env_name]
    MATOMO_API_TOKEN = data.onepassword_item.frontpage_matomo_api_token.credential
  }
}
