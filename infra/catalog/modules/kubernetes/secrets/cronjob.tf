data "onepassword_item" "cronjob_slack_token" {
  vault = var.onepassword_vault_uuid
  title = "cronjob-index-slack-token"
}

resource "kubernetes_secret" "cronjob-index-secret" {
  metadata {
    name = "cronjob-index-search-api-secrets"
  }

  data = {
    SLACK_TOKEN = data.onepassword_item.cronjob_slack_token.credential
  }
}
