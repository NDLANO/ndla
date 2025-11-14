data "onepassword_item" "chartmuseum_basic_auth" {
  vault = var.onepassword_vault_uuid
  title = "ChartMuseum"
}


resource "kubernetes_secret" "chartmuseum-secret" {
  metadata {
    name = "ndla-chartmuseum-secrets"
  }

  data = {
    BASIC_AUTH_USERNAME = data.onepassword_item.chartmuseum_basic_auth.username
    BASIC_AUTH_PASSWORD = data.onepassword_item.chartmuseum_basic_auth.password
  }
}
