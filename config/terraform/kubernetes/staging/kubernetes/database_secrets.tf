variable "databases" {
  type = list(string)
  default = [
    "api-gateway",
    "article-api",
    "audio-api",
    "concept-api",
    "draft-api",
    "frontpage-api",
    "image-api",
    "learningpath-api",
    "myndla-api",
    "taxonomy-api",
    "nodebb"
  ]
}

resource "kubernetes_secret" "database-secrets" {
  for_each = toset(var.databases)
  metadata {
    name = "${each.value}-database"
  }

  data = {
    META_PASSWORD : data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].user_password,
    META_PORT : data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].port,
    META_RESOURCE : data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].database,
    META_SCHEMA : data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].schema,
    META_SERVER : join("", slice(split(":", data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].host), 0, 1)),
    META_USER_NAME : data.terraform_remote_state.kubernetes.outputs.postgres_configs[each.value].schema,
  }
}
