

data "onepassword_item" "google_api_credentials" {
  vault = var.onepassword_vault_uuid
  title = "NDLA_GOOGLE_API_KEY"
}

data "onepassword_item" "uptime_api_token" {
  vault = var.onepassword_vault_uuid
  title = "UPTIME_API_TOKEN"
}

resource "kubernetes_secret" "common-frontend-secret" {
  metadata {
    name = "common-frontend-secrets"
  }

  data = {
    LOGGLY_API_KEY : local.LOGGLY_API_KEY
    NDLA_GOOGLE_API_URL : "https://www.googleapis.com"
    NDLA_GOOGLE_API_KEY : data.onepassword_item.google_api_credentials.credential
    UPTIME_API_TOKEN : data.onepassword_item.uptime_api_token.credential
  }
}
