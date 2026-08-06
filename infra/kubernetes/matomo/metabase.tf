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
