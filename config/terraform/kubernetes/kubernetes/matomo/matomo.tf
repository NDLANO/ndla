locals {
  matomo_namespace            = "default"
  matomo_zone                 = "eu-west-1c"
  matomo_persistent_volume_id = data.terraform_remote_state.matomo.outputs.matomo.persistent-volume-id

  matomo_database_details = data.terraform_remote_state.matomo.outputs.matomo.matomo-database-details
  matomo_database = {
    host          = local.matomo_database_details["host"]
    adapter       = "mysql"
    tables_prefix = "matomo_"
    username      = local.matomo_database_details["user"]
    password      = local.matomo_database_details["password"]
    dbname        = local.matomo_database_details["database"]
  }

  matomo_docker_tag   = "e930891"
  matomo_docker_image = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/matomo"

  metabase_docker_tag   = trimspace("${file("${path.module}/metabase-version.txt")}")
  metabase_docker_image = "metabase/metabase"

  metabase_details = data.terraform_remote_state.matomo.outputs.matomo.metabase-database-details
  metabase_database = {
    host     = local.metabase_details["address"]
    port     = 5432
    username = local.metabase_details["user"]
    password = local.metabase_details["password"]
    dbname   = local.metabase_details["database"]

  }
}

resource "kubernetes_config_map" "matomo-configmap" {
  metadata {
    name      = "matomo-config"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }

  data = {
    "nginx.conf" = file("${path.module}/nginx.conf")
  }
}

resource "kubernetes_deployment" "matomo-deployment" {
  metadata {
    name      = "matomo-deployment"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }
  spec {
    replicas = 1

    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        app = "matomo"
      }
    }
    template {
      metadata {
        namespace = local.matomo_namespace
        labels = {
          app = "matomo"
        }
      }
      spec {
        // This affinity block is required so we only deploy pods on
        // nodes that is in the same zone as the persistent volume.
        affinity {
          node_affinity {
            required_during_scheduling_ignored_during_execution {
              node_selector_term {
                match_expressions {
                  key      = "topology.kubernetes.io/zone"
                  operator = "In"
                  values   = [local.matomo_zone]
                }
              }
            }
          }
        }

        container {
          name              = "matomo-nginx"
          image             = "nginx:alpine"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 80
            protocol       = "TCP"
          }

          volume_mount {
            mount_path = "/config"
            name       = "config"
          }
          volume_mount {
            mount_path = "/var/www/html"
            name       = "html-vol"
          }

          command = ["nginx", "-g", "daemon off;", "-c", "/config/nginx.conf"]
        }

        container {
          name              = "matomo"
          image             = "${local.matomo_docker_image}:${local.matomo_docker_tag}"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 9000
            protocol       = "TCP"
          }

          volume_mount {
            mount_path = "/var/www/html"
            name       = "html-vol"
          }

          env {
            name  = "MATOMO_DATABASE_HOST"
            value = local.matomo_database.host
          }
          env {
            name  = "MATOMO_DATABASE_ADAPTER"
            value = local.matomo_database.adapter
          }
          env {
            name  = "MATOMO_DATABASE_TABLES_PREFIX"
            value = local.matomo_database.tables_prefix
          }
          env {
            name  = "MATOMO_DATABASE_USERNAME"
            value = local.matomo_database.username
          }
          env {
            name  = "MATOMO_DATABASE_PASSWORD"
            value = local.matomo_database.password
          }
          env {
            name  = "MATOMO_DATABASE_DBNAME"
            value = local.matomo_database.dbname
          }
        }

        volume {
          name = "config"
          config_map {
            name = kubernetes_config_map.matomo-configmap.metadata[0].name
          }
        }

        volume {
          name = "html-vol"
          aws_elastic_block_store {
            volume_id = local.matomo_persistent_volume_id
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "matomo-service" {
  metadata {
    name      = "matomo"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "matomo"
    }
  }
  spec {
    type = "ClusterIP"
    port {
      port        = 80
      target_port = "http"
      protocol    = "TCP"
      name        = "http"
    }
    selector = {
      app = "matomo"
    }
  }
}


resource "kubernetes_deployment" "metabase-deployment" {
  metadata {
    name      = "metabase-deployment"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }
  spec {
    replicas = 1

    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        app = "metabase"
      }
    }
    template {
      metadata {
        namespace = local.matomo_namespace
        labels = {
          app = "metabase"
        }
      }
      spec {
        // This affinity block is required so we only deploy pods on
        // nodes that is in the same zone as the persistent volume.
        affinity {
          node_affinity {
            required_during_scheduling_ignored_during_execution {
              node_selector_term {
                match_expressions {
                  key      = "topology.kubernetes.io/zone"
                  operator = "In"
                  values   = [local.matomo_zone]
                }
              }
            }
          }
        }

        container {
          name              = "metabase"
          image             = "${local.metabase_docker_image}:${local.metabase_docker_tag}"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 3000
            protocol       = "TCP"
          }

          env {
            name  = "MB_DB_TYPE"
            value = "postgres"
          }
          env {
            name  = "MB_DB_DBNAME"
            value = local.metabase_database.dbname
          }
          env {
            name  = "MB_DB_PORT"
            value = local.metabase_database.port
          }

          env {
            name  = "MB_DB_USER"
            value = local.metabase_database.username
          }

          env {
            name  = "MB_DB_PASS"
            value = local.metabase_database.password
          }

          env {
            name  = "MB_DB_HOST"
            value = local.metabase_database.host
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "metabase-service" {
  metadata {
    name      = "metabase"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "metabase"
    }
  }
  spec {
    type = "ClusterIP"
    port {
      port        = 80
      target_port = "http"
      protocol    = "TCP"
      name        = "http"
    }
    selector = {
      app = "metabase"
    }
  }
}


resource "kubernetes_secret" "matomo_secret" {
  metadata {
    name = "matomo-database"
  }

  data = {
    META_USER_NAME  = local.matomo_database.username
    META_PASSWORD   = local.matomo_database.password
    META_PORT       = join("", slice(split(":", local.matomo_database.host), 1, 2))
    META_RESOURCE   = local.matomo_database.dbname
    META_SERVER     = join("", slice(split(":", local.matomo_database.host), 0, 1))
    META_DRIVER     = "mysql"
  }
}