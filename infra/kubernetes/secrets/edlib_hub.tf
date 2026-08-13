# =====================================================================
# Edlib Hub - secrets
#
# Runtime configuration for the Hub Laravel app. The DB credentials
# themselves live in the auto-generated `edlib-hub-database` secret
# created by ../database-secrets.tf.
# =====================================================================

resource "random_password" "edlib_hub_app_key" {
  count   = var.enable_edlib ? 1 : 0
  length  = 32
  special = false

  lifecycle {
    ignore_changes = [length, special]
  }
}

data "onepassword_item" "contentauthor_lti" {
  count = var.enable_edlib ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "edlib-contentauthor-lti-${local.lookup_env}"
}

data "onepassword_item" "nightwatch-hub" {
  count = var.enable_edlib ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "edlib-hub-nightwatch-${local.lookup_env}"
}

locals {
  edlib_hub_bucket      = try(var.edlib_data.hub.s3_bucket_name, "")
  edlib_hub_bucket_url  = try(var.edlib_data.hub.s3_bucket_url, "")
  edlib_hub_valkey_host = try(var.edlib_data.valkey.host, "")
  edlib_hub_valkey_port = tostring(try(var.edlib_data.valkey.port, 6379))
  edlib_hub_meili_key   = try(var.edlib_data.meilisearch.master_key, "")
}

resource "kubernetes_secret" "edlib_hub" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-hub"
    namespace = "default"
  }

  data = {
    APP_KEY = "base64:${base64encode(random_password.edlib_hub_app_key[0].result)}"

    REDIS_HOST = local.edlib_hub_valkey_host
    REDIS_PORT = local.edlib_hub_valkey_port

    AWS_BUCKET = local.edlib_hub_bucket

    MEILISEARCH_HOST = "http://edlib-meilisearch.default.svc.cluster.local:7700"
    MEILISEARCH_KEY  = local.edlib_hub_meili_key

    AUTH0_CLIENT_ID = try(data.onepassword_item.auth0_personal_client.username, "")
    AUTH0_BASE_URL  = replace(replace("https://ndla-${var.env_name}.eu.auth0.com", "-local.", "-test."), "-prod.", "")

    CONTENTAUTHOR_LTI_KEY    = try(data.onepassword_item.contentauthor_lti[0].username, "")
    CONTENTAUTHOR_LTI_SECRET = try(data.onepassword_item.contentauthor_lti[0].credential, "")
  }
}
