data "onepassword_item" "feide_client" {
  vault = var.onepassword_vault_uuid
  title = "feide-client-${local.feide_env}"
}

data "onepassword_item" "zendesk_widget_key" {
  vault = var.onepassword_vault_uuid
  title = "zendesk-widget-key"
}

data "onepassword_item" "formbricks_id" {
  vault = var.onepassword_vault_uuid
  title = "formbricks-id-${local.feide_env}"
}

data "onepassword_item" "monsido" {
  count = var.env_name == "prod" ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "MONSIDO_TOKEN"
}

data "onepassword_item" "nodebb-secret" {
  vault = var.onepassword_vault_uuid
  title = "NODEBB_SECRET"
}

data "onepassword_item" "ndla_lti_oauth_secret_key" {
  vault = var.onepassword_vault_uuid
  title = "NDLA_LTI_OAUTH_SECRET_KEY"
}

locals {
  shared_ndla_frontend_keys = {
    FEIDE_CLIENT_ID           = data.onepassword_item.feide_client.username
    FEIDE_CLIENT_SECRET       = data.onepassword_item.feide_client.credential
    FORMBRICKS_ID             = data.onepassword_item.formbricks_id.credential
    NODEBB_SECRET             = data.onepassword_item.nodebb-secret.credential
    NDLA_ZENDESK_WIDGET_KEY   = data.onepassword_item.zendesk_widget_key.credential
    NDLA_LTI_OAUTH_SECRET_KEY = data.onepassword_item.ndla_lti_oauth_secret_key.credential
  }

  feide_env = contains(["test", "staging"], local.lookup_env) ? "test" : "prod"
}

resource "kubernetes_secret" "ndla-frontend-secret" {
  metadata {
    name = "ndla-frontend-secrets"
  }

  data = merge({
    test = {
      MATOMO_URL           = "https://tall.ndla.no"
      MATOMO_TAGMANAGER_ID = "container_sp23zBP7_test_8c894f44539601c6f3ce54df"
    }
    staging = {
      MATOMO_URL           = "https://tall.ndla.no"
      MATOMO_TAGMANAGER_ID = "container_sp23zBP7_staging_b0b232bb2aed52950f3a2913"
    }
    prod = {
      MATOMO_URL           = "https://tall.ndla.no"
      MATOMO_TAGMANAGER_ID = "container_sp23zBP7"
      MONSIDO_TOKEN        = try(data.onepassword_item.monsido[0].credential, "")
    }
  }[local.lookup_env], local.shared_ndla_frontend_keys)
}
