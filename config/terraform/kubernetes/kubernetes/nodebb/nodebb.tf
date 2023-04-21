locals {
  nodebb_namespace = "default"
}

data "terraform_remote_state" "environment_nodebb" {
  backend = "s3"

  config = {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/${var.env_name}-environment.tfstate"
    region  = "eu-central-1"
  }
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
          image = "ghcr.io/nodebb/nodebb" # Replace with your desired NodeBB image
          #env {
          #  name  = "DATABASE_URL"
          #  value = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].host
          #  #value = join("", slice(split(":", data.terraform_remote_state.environment_nodebb.outputs.postgres_configs[nodebb].host), 0, 1)) # Replace with your PostgreSQL connection string
          #}
          #env {
          #  name  = "REDIS_URL"
          #  value = "redis://nodebb-redis.abcdef.use1.cache.amazonaws.com:6379" # Replace with your Redis connection string
          #}
          #env {
          #  name  = "S3_ENDPOINT"
          #  value = "http://nodebb-uploads.${var.env_name}.ndla.no.s3-website-eu-west-1.amazonaws.com" # Replace with your desired S3 endpoint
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
      target_port = 4567
      protocol    = "TCP"
      name        = "http"
    }
    selector = {
      app = "nodebb"
    }
  }
}
