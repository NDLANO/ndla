terraform {
  required_providers {
    onepassword = {
      source  = "1Password/onepassword"
      version = "2.2.0"
    }
  }
}


data "onepassword_item" "nodebb_admin_login" {
  vault = var.onepassword_vault_uuid
  title = "Grupper (NodeBB)"
}

data "onepassword_item" "nodebb-secret" {
  vault = var.onepassword_vault_uuid
  title = "nodebb-config-secret"
}

resource "kubernetes_secret" "nodebb-admin-secret" {
  metadata {
    name = "nodebb-admin-secret"
  }

  data = {
    "DATABASE"       = "postgres"
    "URL"            = "grupper.test.ndla.no"
    "PORT"           = "4567"
    "DB_PORT"        = local.environment.postgres_configs["nodebb"].port
    "DB_HOST"        = join("", slice(split(":", local.environment.postgres_configs["nodebb"].host), 0, 1))
    "DB_USER"        = local.environment.postgres_configs["nodebb"].user
    "DB_PASSWORD"    = local.environment.postgres_configs["nodebb"].password
    "DB_NAME"        = local.environment.postgres_configs["nodebb"].database
    "ADMIN_EMAIL"    = "ndla@knowit.no"
    "ADMIN_PASSWORD" = data.onepassword_item.nodebb_admin_login.password
    "ADMIN_USERNAME" = data.onepassword_item.nodebb_admin_login.username
  }

  type = "Opaque"
}
