locals {
  nodebb_namespace = "default"
  persistent_volume_id = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_persistent_volume
  nodebb_zone = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_availability_zone

  matomo_docker_tag   = ""
  matomo_docker_image = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/nodebb"
}

data "terraform_remote_state" "environment_nodebb" {
  backend = "s3"

  config = {
    bucket  = "terraform-state-files.ndla"
    key     = "kubernetes/${var.env_name}-terraform.tfstate"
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
          image = "ghcr.io/nodebb/nodebb" # Replace with your desired NodeBB image
          #command = ["/bin/bash"]
          #args = ["-c", "./nodebb setup && ./nodebb start"]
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
