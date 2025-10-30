locals {
  local_postgres_image = "postgres:17.5"

  postgres_schemas = [
    "article-api",
    "audio-api",
    "concept-api",
    "draft-api",
    "frontpage-api",
    "image-api",
    "learningpath-api",
    "taxonomy-api",
    "myndla-api",
    "nodebb"
  ]

  local_postgres_password = "hemmelig"
  local_postgres_configs = {
    for schema in local.postgres_schemas :
    schema => {
      user          = "postgres"
      password      = local.local_postgres_password
      user_password = local.local_postgres_password
      host          = "postgres:5432"
      port          = 5432
      address       = "postgres"
      schema        = replace(schema, "-", "_")
      database      = "postgres"
      username      = "postgres"
    }
  }
}

resource "kubernetes_deployment_v1" "postgres-deployment" {
  metadata {
    name      = "postgres"
    namespace = "default"
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "postgres"
      }
    }

    template {
      metadata {
        labels = {
          app = "postgres"
        }
      }
      spec {
        volume {
          name = "data"
          persistent_volume_claim {
            claim_name = kubernetes_persistent_volume_claim_v1.postgres-volume-claim.metadata[0].name
          }

        }
        container {
          name  = "postgres"
          image = local.local_postgres_image
          volume_mount {
            name       = "data"
            mount_path = "/var/lib/postgresql/data"
          }
          port {
            container_port = 5432
          }
          env {
            name  = "POSTGRES_PASSWORD"
            value = "hemmelig"
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "postgres-service" {
  metadata {
    name      = "postgres"
    namespace = "default"
    labels = {
      app = "postgres"
    }
  }
  spec {
    selector = {
      app = "postgres"
    }
    port {
      port        = 5432
      target_port = 5432
    }
    type = "ClusterIP"
  }
}

resource "kubernetes_service_v1" "postgres-external-service" {
  metadata {
    name      = "postgres-external"
    namespace = "default"
    labels = {
      app = "postgres"
    }
  }
  spec {
    selector = {
      app = "postgres"
    }
    port {
      port        = 5432
      target_port = 5432
      node_port   = 31020
    }
    type = "NodePort"
  }

}

resource "kubernetes_persistent_volume_claim_v1" "postgres-volume-claim" {
  metadata {
    name      = "postgres-pv-claim"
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
