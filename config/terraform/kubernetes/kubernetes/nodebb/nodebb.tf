locals {
  nodebb_namespace = "default"
  persistent_volume_id = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_persistent_volume
  nodebb_zone         = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_availability_zone

  nodebb_docker_tag   = "8b1bef1"
  nodebb_docker_image = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/nodebb"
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
        
        affinity {
          node_affinity {
            required_during_scheduling_ignored_during_execution {
              node_selector_term {
                match_expressions {
                  key      = "topology.kubernetes.io/zone"
                  operator = "In"
                  values   = [local.nodebb_zone]
                }
              }
            }
          }
        }
        container {
          name  = "nodebb"
          image =  "${local.nodebb_docker_image}:${local.nodebb_docker_tag}"
          env {
            name  = "DATABASE"
            value = "postgres"
          }
          env {
            name  = "URL"
            value = "grupper.test.ndla.no"
          }
          env {
            name  = "PORT"
            value = "4567"
          }
          env {
            name  = "DB_PORT"
            value = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].port
          }
          env {
            name  = "DB_HOST"
            value = join("", slice(split(":", data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].host), 0, 1))
            #value = join("", slice(split(":", data.terraform_remote_state.environment_nodebb.outputs.postgres_configs[nodebb].host), 0, 1)) # Replace with your PostgreSQL connection string
          }
          env {
            name  = "DB_USER"
            value = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].user
          }
          env {
            name  = "DB_PASSWORD"
            value = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].password
          }
          env {
            name  = "DB_NAME"
            value = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].database
          }
          env {
            name = "ADMIN_USERNAME"
            value = "ndla_admin"
          }
          env {
            name = "ADMIN_PASSWORD"
            value = "cake123456"
          }
          env {
            name = "ADMIN_EMAIL"
            value = "***REMOVED***"
          }
          /* env {
            name = "ADMIN_EMAIL"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_EMAIL"
              }
            }
          }

          env {
            name = "ADMIN_PASSWORD"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_PASSWORD"
              }
            }
          }

          env {
            name = "ADMIN_USERNAME"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_USERNAME"
              }
            }
          } */
          volume_mount {
            mount_path = "/data"
            name       = "nodebb-persistent-storage"
          }
          port {
            container_port = 4567 # Replace with your desired NodeBB port
          }
        }
        volume {
          name = "nodebb-persistent-storage"
          aws_elastic_block_store {
            volume_id = local.persistent_volume_id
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
