locals {
  airbyte_chart_version = trimspace(file("${path.module}/airbyte-helm-chart-version.txt"))
  airbyte_namespace     = "airbyte"

  airbyte_database_details = local.environment.matomo.airbyte-database-details
  airbyte_s3_bucket_name   = local.environment.airbyte-s3-bucket-name
  airbyte_db = {
    host     = local.airbyte_database_details["address"]
    username = local.airbyte_database_details["user"]
    port     = local.airbyte_database_details["port"]
    password = local.airbyte_database_details["password"]
    database = local.airbyte_database_details["database"]
  }
}

output "airbyte_namespace" {
  value = local.airbyte_namespace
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
    "DATABASE_USER"     = local.airbyte_db.username
    "DATABASE_PASSWORD" = local.airbyte_db.password
  }
}

resource "helm_release" "airbyte-release" {
  name       = "airbyte"
  chart      = "airbyte"
  version    = local.airbyte_chart_version
  repository = var.repositories.airbyte.url
  namespace  = local.airbyte_namespace

  set = [{
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "global.serviceAccountName"
    value = "airbyte-admin"
    }, {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.create"
    value = "true"
    }, {
    // https://github.com/airbytehq/airbyte/issues/7211#issuecomment-2166752822
    name  = "serviceAccount.name"
    value = "airbyte-admin"
    }, {
    name  = "postgresql.enabled"
    value = "false"
    }, {
    name  = "externalDatabase.host"
    value = local.airbyte_db.host
    }, {
    name  = "externalDatabase.user"
    value = local.airbyte_db.username
    }, {
    name  = "externalDatabase.database"
    value = local.airbyte_db.database
    }, {
    name  = "externalDatabase.password"
    value = ""
    }, {
    name  = "externalDatabase.existingSecret"
    value = kubernetes_secret_v1.airbyte-db-secret.metadata.0.name
    }, {
    name  = "externalDatabase.existingSecretPasswordKey"
    value = "DATABASE_PASSWORD"
    }, {
    name  = "externalDatabase.port"
    value = local.airbyte_db.port
    }, {
    name  = "externalDatabase.jdbcUrl"
    value = ""
    }, {
    name  = "global.database.type"
    value = "external"
    }, {
    name  = "global.database.host"
    value = local.airbyte_db.host
    }, {
    name  = "global.database.port"
    value = local.airbyte_db.port
    }, {
    name  = "global.database.user"
    value = local.airbyte_db.username
    }, {
    name  = "global.database.database"
    value = local.airbyte_db.database
    }, {
    name  = "global.database.secretName"
    value = kubernetes_secret_v1.airbyte-db-secret.metadata.0.name
    }, {
    name  = "global.database.userSecretKey"
    value = "DATABASE_USER"
    }, {
    name  = "global.database.passwordSecretKey"
    value = "DATABASE_PASSWORD"
    }, {
    name  = "global.storage.type"
    value = "s3"
    }, {
    name  = "global.storage.s3.region"
    value = "eu-west-1"
    }, {
    name  = "global.storage.s3.authenticationType"
    value = "instanceProfile"
    }, {
    name  = "global.storage.bucket.log"
    value = local.airbyte_s3_bucket_name
    }, {
    name  = "global.storage.bucket.state"
    value = local.airbyte_s3_bucket_name
    }, {
    name  = "global.storage.bucket.workloadOutput"
    value = local.airbyte_s3_bucket_name
  }]
}
