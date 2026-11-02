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
          image = "valkey/valkey:9.0@sha256:7e1deda01b64ece3167d370ab5be3452d29734feec22cbcbc69b3a64f6859d6d"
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

