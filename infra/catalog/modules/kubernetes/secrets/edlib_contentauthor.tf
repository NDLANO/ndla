# =====================================================================
# Edlib Content Author - secrets
#
# Runtime configuration for the Content Author Laravel app plus a
# dedicated database secret (MariaDB credentials aren't covered by the
# Postgres-only `database-secrets.tf` generator).
# =====================================================================

resource "random_password" "edlib_ca_app_key" {
  count   = var.enable_edlib ? 1 : 0
  length  = 32
  special = false

  lifecycle {
    ignore_changes = [length, special]
  }
}

data "onepassword_item" "h5p-consumer" {
  count = var.enable_edlib ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "edlib-contentauthor-lti-${local.lookup_env}"
}

data "onepassword_item" "edlib_ca_brightcove" {
  count = var.enable_edlib ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "edlib-contentauthor-brightcove"
}

data "onepassword_item" "nightwatch-ca" {
  count = var.enable_edlib ? 1 : 0
  vault = var.onepassword_vault_uuid
  title = "edlib-contentauthor-nightwatch-${local.lookup_env}"
}

locals {
  edlib_ca_bucket      = try(var.edlib_data.contentauthor.s3_bucket_name, "")
  edlib_ca_bucket_url  = "https://cdn.${replace("${var.env_name}.ndla.no", "prod.", "")}"
  edlib_ca_valkey_host = try(var.edlib_data.valkey.host, "")
  edlib_ca_valkey_port = tostring(try(var.edlib_data.valkey.port, 6379))
  edlib_ca_db          = try(var.edlib_data.contentauthor.database, null)
  edlib_ca_ndla_api    = "https://api.${replace("${var.env_name}.ndla.no", "prod.", "")}"
}

resource "kubernetes_secret" "edlib_contentauthor_database" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-contentauthor-database"
    namespace = "default"
  }

  data = {
    DB_HOST     = try(join("", slice(split(":", local.edlib_ca_db.host), 0, 1)), "")
    DB_PORT     = tostring(try(local.edlib_ca_db.port, 3306))
    DB_DATABASE = try(local.edlib_ca_db.database, "")
    DB_USERNAME = try(local.edlib_ca_db.user, "")
    DB_PASSWORD = try(local.edlib_ca_db.password, "")
  }
}

resource "kubernetes_secret" "edlib_contentauthor" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-contentauthor"
    namespace = "default"
  }

  data = {
    APP_KEY = "base64:${base64encode(random_password.edlib_ca_app_key[0].result)}"

    REDIS_HOST = local.edlib_ca_valkey_host
    REDIS_PORT = local.edlib_ca_valkey_port

    AWS_BUCKET = local.edlib_ca_bucket
    # AWS_URL    = local.edlib_ca_bucket_url

    H5P_CONSUMER_KEY    = try(data.onepassword_item.h5p-consumer[0].username, "")
    H5P_CONSUMER_SECRET = try(data.onepassword_item.h5p-consumer[0].credential, "")

    NYNORSKROBOTEN_DOMAIN = "https://nynorsk.cloud"
    NYNORSKROBOTEN_TOKEN  = data.onepassword_item.ntb-token.credential

    NDLA_H5P_VIDEO_ACCOUNT_ID     = "4806596774001"
    NDLA_H5P_VIDEO_ADAPTER_KEY    = try(data.onepassword_item.edlib_ca_brightcove[0].username, "")
    NDLA_H5P_VIDEO_ADAPTER_SECRET = try(data.onepassword_item.edlib_ca_brightcove[0].credential, "")
  }
}
