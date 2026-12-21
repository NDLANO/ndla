# =====================================================================
# Local MariaDB / MySQL (k3d)
#
# Single-node MariaDB used by `edlib-contentauthor` in the local
# Kubernetes (k3d) environment. The Content Author Laravel app talks
# to it over the `mysql` cluster-internal hostname on port 3306.
#
# The connection details are surfaced via `local.local_mysql_config`
# so `main.tf` can publish them through the synthetic
# `local.environment.edlib_data.contentauthor.database` object, which
# is the same shape the AWS environment puts in remote state. That
# means `secrets/edlib_contentauthor.tf` can read DB credentials the
# same way locally and in AWS.
# =====================================================================

locals {
  local_mysql_port     = 3306
  local_mysql_password = "hemmelig"
  local_mysql_database = "edlibcontentauthor"
  local_mysql_user     = "root"

  # Shape matches `module.edlib-contentauthor-mariadb.database-details`
  # from infra/catalog/modules/aws/component_edlib-contentauthor.tf so that
  # the secrets module's `try(var.edlib_data.contentauthor.database, ...)`
  # access pattern works identically in local and AWS.
  local_mysql_config = {
    host          = "mysql:${local.local_mysql_port}"
    address       = "mysql"
    port          = local.local_mysql_port
    database      = local.local_mysql_database
    user          = local.local_mysql_user
    username      = local.local_mysql_user
    password      = local.local_mysql_password
    user_password = local.local_mysql_password
    schema        = local.local_mysql_database
  }
}

resource "kubernetes_deployment_v1" "mysql-deployment" {
  metadata {
    name      = "mysql"
    namespace = "default"
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "mysql"
      }
    }

    # The MariaDB volume can't be attached to two pods at once.
    strategy {
      type = "Recreate"
    }

    template {
      metadata {
        labels = {
          app = "mysql"
        }
      }
      spec {
        volume {
          name = "data"
          persistent_volume_claim {
            claim_name = kubernetes_persistent_volume_claim_v1.mysql-volume-claim.metadata[0].name
          }
        }
        container {
          name  = "mysql"
          image = "mariadb:11@sha256:2b25eed044d8a905fc485627cd479a424b44561ae5f5a39b63cc3e89edbb20d8"
          volume_mount {
            name       = "data"
            mount_path = "/var/lib/mysql"
          }
          port {
            container_port = local.local_mysql_port
          }
          env {
            name  = "MARIADB_ROOT_PASSWORD"
            value = local.local_mysql_password
          }
          env {
            name  = "MARIADB_DATABASE"
            value = local.local_mysql_database
          }
          env {
            name  = "MARIADB_INITDB_SKIP_TZINFO"
            value = "1"
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "mysql-service" {
  metadata {
    name      = "mysql"
    namespace = "default"
    labels = {
      app = "mysql"
    }
  }
  spec {
    selector = {
      app = "mysql"
    }
    port {
      port        = local.local_mysql_port
      target_port = local.local_mysql_port
    }
    type = "ClusterIP"
  }
}

resource "kubernetes_persistent_volume_claim_v1" "mysql-volume-claim" {
  metadata {
    name      = "mysql-pv-claim"
    namespace = "default"
  }
  spec {
    access_modes       = ["ReadWriteOnce"]
    storage_class_name = "local-path"
    resources {
      requests = {
        storage = "5Gi"
      }
    }
  }
  wait_until_bound = false
}
