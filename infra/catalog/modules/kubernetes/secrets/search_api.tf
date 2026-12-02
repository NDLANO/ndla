data "onepassword_item" "grep_api_credentials" {
  vault = var.onepassword_vault_uuid
  title = "GREP_API_KEY"
}

resource "kubernetes_secret" "search-api-secret" {
  metadata {
    name = "search-api-secrets"
  }

  data = {
    GREP_API_KEY = data.onepassword_item.grep_api_credentials.credential
  }
}
