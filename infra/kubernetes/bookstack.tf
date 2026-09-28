locals {
  bookstack_namespace = "default"
  bookstack_zone      = try(local.environment.bookstack-data.bookstack_availability_zone, null)
  bookstack_url       = var.env_name == "prod" ? "https://kvalitet.ndla.no" : "https://kvalitet.${var.env_name}.ndla.no"

  persistent_volume_id         = try(local.environment.bookstack-data.bookstack_persistent_volume[0], null)
  persistent_volume_sitemap_id = try(local.environment.bookstack-data.bookstack_sitemap_volume[0], null)

  bookstack_docker_image = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/bookstack"
  bookstack_docker_tag   = "c79f6f9"

  META_PASSWORD    = try(local.environment.bookstack-data.database[0].password, null)
  META_PORT        = try(local.environment.bookstack-data.database[0].port, null)
  META_RESOURCE    = try(local.environment.bookstack-data.database[0].database, null)
  META_SCHEMA      = try(local.environment.bookstack-data.database[0].schema, null)
  META_SERVER      = try(join("", slice(split(":", local.environment.bookstack-data.database[0].host), 0, 1)), null)
  META_USER_NAME   = try(local.environment.bookstack-data.database[0].user, null)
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
  prod_robots_txt     = <<EOF
User-agent: *
Disallow: /books/*/export/
EOF
  disallow_robots_txt = <<EOF
User-agent: *
Disallow: /
EOF
}

resource "kubernetes_config_map_v1" "bookstack_theme_misc_config" {
  count = var.enable_bookstack ? 1 : 0
  metadata {
    name      = "bookstack-theme-views-misc-config"
    namespace = local.bookstack_namespace
  }
  data = {
    "robots.blade.php" = var.env_name == "prod" ? local.prod_robots_txt : local.disallow_robots_txt
  }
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

    strategy {
      type = "Recreate"
    }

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
          image             = var.enable_bookstack_cronjob ? "${local.bookstack_docker_image}:${local.bookstack_docker_tag}" : trimspace("lscr.io/linuxserver/bookstack:${file("${path.module}/bookstack-version.txt")}")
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

          env {
            name  = "BS_URL"
            value = local.bookstack_url
          }

          env {
            name = "BS_TOKEN_ID"
            value_from {
              secret_key_ref {
                name = "bookstack-token-secret"
                key  = "BS_TOKEN_ID"
              }
            }
          }

          env {
            name = "BS_TOKEN_SECRET"
            value_from {
              secret_key_ref {
                name = "bookstack-token-secret"
                key  = "BS_TOKEN_SECRET"
              }
            }
          }

          env {
            name  = "APP_THEME"
            value = "ndla"
          }

          env {
            name  = "SESSION_LIFETIME"
            value = "1440"
          }

          env_from {
            secret_ref {
              name = kubernetes_secret.bookstack-secret[0].metadata[0].name
            }
          }

          volume_mount {
            mount_path = "/app/www/themes/ndla/misc"
            name       = "theme"
            read_only  = true
          }

          volume_mount {
            mount_path = "/config"
            name       = "persistent-storage"
          }

          dynamic "volume_mount" {
            for_each = var.enable_bookstack_cronjob == true ? [1] : []
            content {
              mount_path = "/app/www/public/sitemap"
              name       = "sitemap-storage"
            }
          }

        }

        volume {
          name = "theme"
          config_map {
            name = kubernetes_config_map_v1.bookstack_theme_misc_config[0].metadata[0].name
          }
        }

        volume {
          name = "persistent-storage"
          aws_elastic_block_store {
            volume_id = local.persistent_volume_id
          }
        }
        dynamic "volume" {
          for_each = var.enable_bookstack_cronjob == true ? [1] : []
          content {
            name = "sitemap-storage"
            aws_elastic_block_store {
              volume_id = local.persistent_volume_sitemap_id
            }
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

data "onepassword_vault" "ndla-vault" {
  name = "320-NDLA"
}

data "onepassword_item" "bookstack_gmail_credentials" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "Bookstack GMAIL Credentials"
}

data "onepassword_item" "bookstack_app_key" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "Bookstack APP_KEY ${var.env_name}"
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
    APP_KEY = data.onepassword_item.bookstack_app_key.credential

    DB_HOST     = local.META_SERVER
    DB_PORT     = local.META_PORT
    DB_USER     = local.META_USER_NAME
    DB_PASS     = local.META_PASSWORD
    DB_DATABASE = local.META_RESOURCE

    MAIL_DRIVER     = "smtp"
    MAIL_HOST       = "smtp.gmail.com"
    MAIL_PORT       = "587"
    MAIL_ENCRYPTION = "tls"

    MAIL_USERNAME  = data.onepassword_item.bookstack_gmail_credentials.username
    MAIL_PASSWORD  = data.onepassword_item.bookstack_gmail_credentials.password
    MAIL_FROM      = data.onepassword_item.bookstack_gmail_credentials.username
    MAIL_FROM_NAME = "NDLA - BookStack"

    // https://www.bookstackapp.com/docs/admin/security/#iframe-src-control
    ALLOWED_IFRAME_SOURCES = join(" ", local.whitelisted_domains)
  }
}
