locals {
  // Chart version is different from app version!
  airbyte_v2_chart_version = trimspace(file("${path.module}/airbyte-v2-helm-chart-version.txt"))
  airbyte_version          = trimspace(file("${path.module}/airbyte-helm-app-version.txt"))
  airbyte_v2_namespace     = "airbyte-v2"

  airbyte_v2_database_details = local.environment.matomo.airbyte-database-details
  airbyte_v2_s3_bucket_name   = local.environment.airbyte-s3-bucket-name
  airbyte_v2_db = {
    host     = local.airbyte_v2_database_details["address"]
    username = local.airbyte_v2_database_details["user"]
    port     = local.airbyte_v2_database_details["port"]
    password = local.airbyte_v2_database_details["password"]
    database = local.airbyte_v2_database_details["database"]
  }
}

output "airbyte_v2_namespace" {
  value = local.airbyte_v2_namespace
}

resource "kubernetes_namespace_v1" "airbyte-v2-namespace" {
  metadata {
    name = local.airbyte_v2_namespace
  }
}

resource "kubernetes_secret_v1" "airbyte-v2-db-secret" {
  metadata {
    name      = "airbyte-db-secret"
    namespace = local.airbyte_v2_namespace
  }
  data = {
    "DATABASE_USER"                    = local.airbyte_v2_db.username
    "DATABASE_PASSWORD"                = local.airbyte_v2_db.password
    "CONFIG_DATABASE_REPLICA_USER"     = local.airbyte_v2_db.username
    "CONFIG_DATABASE_REPLICA_PASSWORD" = local.airbyte_v2_db.password
  }
}

resource "helm_release" "airbyte-v2-release" {
  name       = "airbyte-v2"
  chart      = "airbyte"
  version    = local.airbyte_v2_chart_version
  repository = var.repositories.airbyte-v2.url
  namespace  = local.airbyte_v2_namespace

  set = [{
    name  = "global.image.tag"
    value = local.airbyte_version
    }, {
    name  = "global.auth.enabled"
    value = "false"
    }, {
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
    value = local.airbyte_v2_db.host
    }, {
    name  = "externalDatabase.user"
    value = local.airbyte_v2_db.username
    }, {
    name  = "externalDatabase.database"
    value = local.airbyte_v2_db.database
    }, {
    name  = "externalDatabase.password"
    value = ""
    }, {
    name  = "externalDatabase.existingSecret"
    value = kubernetes_secret_v1.airbyte-v2-db-secret.metadata.0.name
    }, {
    name  = "externalDatabase.existingSecretPasswordKey"
    value = "DATABASE_PASSWORD"
    }, {
    name  = "externalDatabase.port"
    value = local.airbyte_v2_db.port
    }, {
    name  = "externalDatabase.jdbcUrl"
    value = ""
    }, {
    name  = "global.database.type"
    value = "external"
    }, {
    name  = "global.database.host"
    value = local.airbyte_v2_db.host
    }, {
    name  = "global.database.port"
    value = local.airbyte_v2_db.port
    }, {
    name  = "global.database.user"
    value = local.airbyte_v2_db.username
    }, {
    name  = "global.database.name"
    value = local.airbyte_v2_db.database
    }, {
    name  = "global.database.secretName"
    value = kubernetes_secret_v1.airbyte-v2-db-secret.metadata.0.name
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
    value = local.airbyte_v2_s3_bucket_name
    }, {
    name  = "global.storage.bucket.state"
    value = local.airbyte_v2_s3_bucket_name
    }, {
    name  = "global.storage.bucket.workloadOutput"
    value = local.airbyte_v2_s3_bucket_name
  }]
}
