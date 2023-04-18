locals {
  nodebb_namespace = "default"
}

resource "kubernetes_deployment" "nodebb" {
  metadata {
    name = "nodebb"
  }
  spec {
    selector {
      match_labels = {
        app = "nodebb"
      }
    }
    replicas = 1 # Update with your desired number of replicas
    template {
      metadata {
        labels = {
          app = "nodebb"
        }
      }
      spec {
        container {
          name  = "nodebb"
          image = "nodebb/docker:2.8" # Replace with your desired NodeBB image
          #env {
          #  name  = "DATABASE_URL"
          #  value = "postgresql://nodebb:password@nodebb-database:5432/nodebb" # Replace with your PostgreSQL connection string
          #}
          #env {
          #  name  = "REDIS_URL"
          #  value = "redis://nodebb-redis.abcdef.use1.cache.amazonaws.com:6379" # Replace with your Redis connection string
          #}
          #env {
          #  name  = "S3_ENDPOINT"
          #  value = "s3.us-west-2.amazonaws.com" # Replace with your desired S3 endpoint
          #}
          #env {
          #  name  = "S3_BUCKET"
          #  value = "nodebb-uploads" # Replace with your desired S3 bucket name
          #   }
          port {
            container_port = 4567 # Replace with your desired NodeBB port
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "nodebb-service" {
  metadata {
    name      = "nodebb"
    namespace = local.nodebb_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "nodebb"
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
      app = "nodebb"
    }
  }
}