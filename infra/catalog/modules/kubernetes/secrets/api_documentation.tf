data "onepassword_item" "api_documentation_personal" {
  vault = var.onepassword_vault_uuid
  title = "auth0-personal-client-${local.lookup_env}"
}

resource "kubernetes_secret" "api-documentation-secret" {
  metadata {
    name = "api-documentation-secrets"
  }

  data = {
    AUTH0_PERSONAL_CLIENT_ID = data.onepassword_item.api_documentation_personal.username
  }
}
