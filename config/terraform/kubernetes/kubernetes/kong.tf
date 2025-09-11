resource "kubernetes_deployment" "konga" {
  metadata {
    name = "konga"
    labels = {
      app = "konga"
    }
  }

  spec {
    replicas = 1

    selector {
      match_labels = {
        app = "konga"
      }
    }

    template {
      metadata {
        labels = {
          app = "konga"
        }
      }

      spec {
        container {
          name  = "konga"
          image = "pantsel/konga:latest"
          port {
            container_port = 1337
          }

          env {
            name  = "KONGA_HOOK_TIMEOUT"
            value = "120000"
          }

          env {
            name  = "NO_AUTH"
            value = "true"
          }

          env {
            name  = "KONGA_SEED_KONG_NODE_DATA_SOURCE_FILE"
            value = "/etc/config/konga_seed_config_data.data"
          }
          volume_mount {
            name       = "konga-config-data"
            mount_path = "/etc/config"
            read_only  = true
          }
        }

        volume {
          name = "konga-config-data"
          config_map {
            name = kubernetes_config_map.konga_config_data.metadata[0].name
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "konga" {
  metadata {
    name = "konga"
  }

  spec {
    selector = {
      app = "konga"
    }

    port {
      port        = 1337
      target_port = 1337
    }

    type = "ClusterIP"
  }
}

resource "kubernetes_config_map" "konga_config_data" {
  metadata {
    name = "konga-config-data"
  }

  data = {
    "konga_seed_config_data.data" = file("${path.module}/konga_seed_config_data.data")
  }
}

locals {
  kong_namespace = "kong"
}

module "kong" {
  source              = "./kong"
  count               = 1
  env_name            = var.env_name
  host_helpers        = local.host_helpers
  helm_repositories   = local.helm_repositories
  cert-manager        = helm_release.cert-manager
  kong_namespace      = local.kong_namespace
  cluster_issuer_name = local.cluster_issuer_name
  enable_matomo       = var.enable_matomo
}
