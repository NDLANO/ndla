data "onepassword_item" "bookstack_token_credentials" {
  count = contains(["test", "prod"], local.lookup_env) ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "bookstack-token-${local.lookup_env}"
}

resource "kubernetes_secret" "bookstack-token-secret" {
  count = contains(["test", "prod"], local.lookup_env) ? 1 : 0
  metadata {
    name = "bookstack-token-secret"
  }

  data = {
    BS_TOKEN_ID     = data.onepassword_item.bookstack_token_credentials[0].username
    BS_TOKEN_SECRET = data.onepassword_item.bookstack_token_credentials[0].credential
  }
}
