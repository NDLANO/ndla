data "onepassword_item" "matomo_api_token" {
  vault = var.onepassword_vault_uuid
  title = "frontpage-api-matomo-token"
}

resource "kubernetes_secret_v1" "frontpage_api_matomo_secrets" {
  metadata {
    name      = "frontpage-api-matomo-secrets"
    namespace = "default"
  }

  data = {
    MATOMO_URL       = "https://tall.ndla.no"
    MATOMO_SITE_ID   = "3"
    MATOMO_API_TOKEN = data.onepassword_item.matomo_api_token.credential
  }
}
