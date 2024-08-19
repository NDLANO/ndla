locals {
  airbyte_chart_version = trimspace(file("${path.module}/airbyte-helm-chart-version.txt"))
  airbyte_namespace = "airbyte"

  airbyte_database_details = data.terraform_remote_state.matomo.outputs.matomo.airbyte-database-details
  airbyte_db = {
    host          = local.airbyte_database_details["address"]
    username      = local.airbyte_database_details["user"]
    port          = local.airbyte_database_details["port"]
    password      = local.airbyte_database_details["password"]
    database      = local.airbyte_database_details["database"]
  }
}

output "airbyte_namespace" {
  value = local.airbyte_namespace
}

resource "helm_release" "airbyte" {
  # TODO: Delete this once all data is migrated
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = "default"

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "global.serviceAccountName"
    value = "airbyte-admin"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.create"
    value = "true"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.name"
    value = "airbyte-admin"
  }
}

resource "kubernetes_namespace_v1" "airbyte-namespace" {
  metadata {
    name = local.airbyte_namespace
  }
}

resource "kubernetes_secret_v1" "airbyte-db-secret" {
    metadata {
      name      = "airbyte-db-secret"
      namespace = local.airbyte_namespace
    }
  data = {
    "DATABASE_USER" = local.airbyte_db.username
    "DATABASE_PASSWORD" = local.airbyte_db.password
  }
}

resource "helm_release" "airbyte-release" {
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = local.airbyte_namespace

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "global.serviceAccountName"
    value = "airbyte-admin"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.create"
    value = "true"
  }

  set {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.name"
    value = "airbyte-admin"
  }

  set {
    name = "postgresql.enabled"
    value = "false"
  }

  set {
    name = "externalDatabase.host"
    value = local.airbyte_db.host
  }

  set {
    name = "externalDatabase.user"
    value = local.airbyte_db.username
  }

  set {
    name = "externalDatabase.database"
    value = local.airbyte_db.database
  }

  set {
    name = "externalDatabase.password"
    value = ""
  }

  set {
    name = "externalDatabase.existingSecret"
    value = kubernetes_secret_v1.airbyte-db-secret.metadata.0.name
  }

  set {
    name = "externalDatabase.existingSecretPasswordKey"
    value = "DATABASE_PASSWORD"
  }


  set {
    name = "externalDatabase.port"
    value = local.airbyte_db.port
  }

  set {
    name = "externalDatabase.jdbcUrl"
    value = ""
  }

  set {
    name = "global.database.type"
    value = "external"
  }

  set {
    name = "global.database.host"
    value = local.airbyte_db.host
  }

  set {
    name = "global.database.port"
    value = local.airbyte_db.port
  }

  set {
      name = "global.database.user"
      value = local.airbyte_db.username
  }

  set {
    name = "global.database.database"
    value = local.airbyte_db.database
  }


  set {
    name = "global.database.secretName"
    value = kubernetes_secret_v1.airbyte-db-secret.metadata.0.name
  }

  set {
    name = "global.database.userSecretKey"
    value = "DATABASE_USER"
  }
  set {
    name = "global.database.passwordSecretKey"
    value = "DATABASE_PASSWORD"
  }

}
