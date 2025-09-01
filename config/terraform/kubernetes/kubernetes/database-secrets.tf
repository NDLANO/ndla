locals {
  database_keys = keys(local.environment.postgres_configs)
}
resource "kubernetes_secret" "database-secrets" {
  for_each = toset(local.database_keys)
  metadata {
    name = "${each.value}-database"
  }

  data = {
    META_PASSWORD : local.environment.postgres_configs[each.value].user_password,
    META_PORT : local.environment.postgres_configs[each.value].port,
    META_RESOURCE : local.environment.postgres_configs[each.value].database,
    META_SCHEMA : local.environment.postgres_configs[each.value].schema,
    META_SERVER : join("", slice(split(":", local.environment.postgres_configs[each.value].host), 0, 1)),
    META_USER_NAME : local.environment.postgres_configs[each.value].schema,
  }
}

