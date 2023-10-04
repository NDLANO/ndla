locals {
  bookstack_namespace = "default"
  bookstack_zone      = try(data.terraform_remote_state.environment.outputs.bookstack-data.bookstack_availability_zone, null)

  persistent_volume_id = try(data.terraform_remote_state.environment.outputs.bookstack-data.bookstack_persistent_volume[0], null)

  META_PASSWORD    = try(data.terraform_remote_state.environment.outputs.bookstack-data.database[0].password, null)
  META_PORT        = try(data.terraform_remote_state.environment.outputs.bookstack-data.database[0].port, null)
  META_RESOURCE    = try(data.terraform_remote_state.environment.outputs.bookstack-data.database[0].database, null)
  META_SCHEMA      = try(data.terraform_remote_state.environment.outputs.bookstack-data.database[0].schema, null)
  META_SERVER      = try(join("", slice(split(":", data.terraform_remote_state.environment.outputs.bookstack-data.database[0].host), 0, 1)), null)
  META_USER_NAME   = try(data.terraform_remote_state.environment.outputs.bookstack-data.database[0].user, null)
  bookstack_domain = replace("kvalitet.${var.env_name}.ndla.no", "prod.", "")
  whitelisted_domains = [
    "https://figma.com/",
    "https://www.figma.com/",
    "http://players.brightcove.net/4806596774001/",
    "https://h5p.ndla.no",
    "https://ndla.no",
    "https://*.ndla.no",
    "https://nrk.no",
    "https://*.nrk.no",
    "https://www.nrk.no/skole",
    "https://vimeo.com",
    "https://*.vimeo.com",
    "https://viewer.diagrams.net/"
  ]
}

resource "kubernetes_deployment" "bookstack-deployment" {
  count = var.enable_bookstack ? 1 : 0
  metadata {
    name      = "bookstack-bookstack"
    namespace = local.bookstack_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "bookstack-bookstack"
      name                           = "bookstack-bookstack"
      component                      = "bookstack"
    }
  }
  spec {
    replicas = 1
    selector {
      match_labels = {
        name = "bookstack-bookstack"
      }
    }
    template {
      metadata {
        labels = {
          app       = "bookstack-bookstack"
          name      = "bookstack-bookstack"
          component = "bookstack"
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
                  values   = [local.bookstack_zone]
                }
              }
            }
          }
        }

        container {
          name              = "bookstack-bookstack"
          image             = "lscr.io/linuxserver/bookstack:23.08.2"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 80
            protocol       = "TCP"
          }

          resources {
            requests = {
              cpu    = "100m"
              memory = "300Mi"
            }
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          env_from {
            secret_ref {
              name = kubernetes_secret.bookstack-secret[0].metadata[0].name
            }
          }

          volume_mount {
            mount_path = "/config"
            name       = "persistent-storage"
          }

        }

        volume {
          name = "persistent-storage"
          aws_elastic_block_store {
            volume_id = local.persistent_volume_id
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "bookstack-service" {
  count = var.enable_bookstack ? 1 : 0
  metadata {
    name      = "bookstack"
    namespace = local.bookstack_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "bookstack"
      name                           = "bookstack-bookstack"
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
      name = "bookstack-bookstack"
    }
  }
}

resource "kubernetes_secret" "bookstack-secret" {
  count = var.enable_bookstack ? 1 : 0
  metadata {
    name = "bookstack"
  }

  data = {
    PUID = "1000"
    GPID = "1000"

    APP_URL = "https://${local.bookstack_domain}"

    DB_HOST     = local.META_SERVER
    DB_PORT     = local.META_PORT
    DB_USER     = local.META_USER_NAME
    DB_PASS     = local.META_PASSWORD
    DB_DATABASE = local.META_RESOURCE

    MAIL_DRIVER     = "smtp"
    MAIL_HOST       = "smtp.gmail.com"
    MAIL_PORT       = "587"
    MAIL_ENCRYPTION = "tls"

    MAIL_USERNAME  = local.bookstack_gmail_username
    MAIL_PASSWORD  = local.bookstack_gmail_password
    MAIL_FROM      = local.bookstack_gmail_username
    MAIL_FROM_NAME = "NDLA - BookStack"

    // https://www.bookstackapp.com/docs/admin/security/#iframe-src-control
    ALLOWED_IFRAME_SOURCES = join(" ", local.whitelisted_domains)
  }
}
