locals {
  nodebb_namespace     = "default"
  persistent_volume_id = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_persistent_volume
  nodebb_zone          = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_availability_zone

  nodebb_docker_tag   = "aba3639"
  nodebb_docker_image = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/nodebb"
}

data "terraform_remote_state" "environment_nodebb" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-environment.tfstate"
    region = "eu-central-1"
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
          image = "${local.nodebb_docker_image}:${local.nodebb_docker_tag}"
          env {
            name = "NODEBB_DATABASE"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DATABASE"
              }
            }
          }
          env {
            name = "NODEBB_URL"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "URL"
              }
            }
          }
          env {
            name = "NODEBB_PORT"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "PORT"
              }
            }
          }
          env {
            name = "NODEBB_DB_PORT"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DB_PORT"
              }
            }
          }
          env {
            name = "NODEBB_DB_HOST"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DB_HOST"
              }
            }
          }
          env {
            name = "NODEBB_DB_USER"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DB_USER"
              }
            }
          }
          env {
            name = "NODEBB_DB_PASSWORD"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DB_PASSWORD"
              }
            }
          }
          env {
            name = "NODEBB_DB_NAME"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "DB_NAME"
              }
            }
          }
          env {
            name = "NODEBB_ADMIN_EMAIL"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_EMAIL"
              }
            }
          }

          env {
            name = "NODEBB_ADMIN_PASSWORD"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_PASSWORD"
              }
            }
          }

          env {
            name = "NODEBB_ADMIN_USERNAME"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.nodebb-admin-secret.metadata[0].name
                key  = "ADMIN_USERNAME"
              }
            }
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }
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
