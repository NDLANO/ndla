locals {
  database_keys = [for k, v in local.environment.postgres_configs : k if v != null]
  # An api holds a connection per index it builds, up to three at a time, and needs one more to look up a table's columns
  # the first time it's used.
  db_max_connections_obj = var.env_name == "local" ? {
    META_MAX_CONNECTIONS : "4"
  } : {}
}
resource "kubernetes_secret" "database-secrets" {
  for_each = toset(local.database_keys)
  metadata {
    name = "${each.value}-database"
  }

  data = merge({
    META_PASSWORD : local.environment.postgres_configs[each.value].user_password,
    META_PORT : local.environment.postgres_configs[each.value].port,
    META_RESOURCE : local.environment.postgres_configs[each.value].database,
    META_SCHEMA : local.environment.postgres_configs[each.value].schema,
    META_SERVER : join("", slice(split(":", local.environment.postgres_configs[each.value].host), 0, 1)),
    META_USER_NAME : local.environment.postgres_configs[each.value].username,
  }, local.db_max_connections_obj)
}

