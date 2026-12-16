locals {
  local_valkey_port = 6379
}

resource "kubernetes_deployment_v1" "valkey-deployment" {
  metadata {
    name      = "valkey"
    namespace = "default"
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "valkey"
      }
    }

    template {
      metadata {
        labels = {
          app = "valkey"
        }
      }
      spec {
        container {
          name  = "valkey"
          image = "valkey/valkey:9.0@sha256:576f01afef3e5fa0110d73dfc24b33369a16c74c16d5f31846c71fc345355d9d"
          port {
            container_port = local.local_valkey_port
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "valkey-service" {
  metadata {
    name      = "valkey"
    namespace = "default"
    labels = {
      app = "valkey"
    }
  }
  spec {
    selector = {
      app = "valkey"
    }
    port {
      port        = local.local_valkey_port
      target_port = local.local_valkey_port
    }
    type = "ClusterIP"
  }
}

