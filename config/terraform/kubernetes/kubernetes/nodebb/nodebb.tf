locals {
  nodebb_namespace     = "default"
  persistent_volume_id = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_persistent_volume
  nodebb_zone          = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_availability_zone
  efs_id               = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_efs_id
  access_point_id      = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_access_point_id
  redis_host           = data.terraform_remote_state.environment_nodebb.outputs.nodebb-data.nodebb_redis_host
  nodebb_docker_tag    = trimspace(file("${path.module}/docker-tag.txt"))
  nodebb_docker_image  = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/nodebb"
  num_replicas         = 2


  config_json = {
    url          = replace("https://arena.${var.env_name}.ndla.no", "prod.", "")
    secret       = local.nodebb_secret
    database     = "postgres",
    port         = "4567",
    isCluster    = true,
    jobsDisabled = true,
    postgres = {
      host     = join("", slice(split(":", data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].host), 0, 1)),
      port     = tostring(data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].port)
      username = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].user
      password = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].password
      database = data.terraform_remote_state.environment_nodebb.outputs.postgres_configs["nodebb"].database,
      ssl      = false
    },
    redis = {
      host     = local.redis_host
      port     = "6379",
      database = 0
    }
  }

  main_config_json = merge(local.config_json, { jobsDisabled = false })
}

data "terraform_remote_state" "environment_nodebb" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${var.env_name}-environment.tfstate"
    region = "eu-central-1"
  }
}

resource "kubernetes_secret_v1" "nodebb-config-json" {
  metadata {
    name      = "nodebb-config-json"
    namespace = local.nodebb_namespace
  }
  data = {
    "config-main.json"    = jsonencode(local.main_config_json)
    "config-replica.json" = jsonencode(local.config_json)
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
    replicas = 0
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
          env_from {
            secret_ref {
              name = "nodebb-admin-secret"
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
            container_port = 4567
          }
          resources {
            limits = {
              memory = "1Gi"
            }
            requests = {
              cpu    = "200m"
              memory = "1Gi"
            }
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

resource "kubernetes_persistent_volume_v1" "efs-pv" {
  metadata {
    name = "nodebb-efs-pv"
    labels = {
      "app.kubernetes.io/name" = "nodebb"
    }
  }

  spec {
    capacity = {
      storage = "5Gi"
    }

    volume_mode                      = "Filesystem"
    access_modes                     = ["ReadWriteMany"]
    persistent_volume_reclaim_policy = "Retain"
    storage_class_name               = "efs-sc"
    persistent_volume_source {
      csi {
        driver        = "efs.csi.aws.com"
        volume_handle = local.efs_id
      }
    }
  }
}

resource "kubernetes_persistent_volume_claim_v1" "efs-pvc" {
  metadata {
    name = "nodebb-efs-pvc"
  }
  spec {
    selector {
      match_labels = {
        "app.kubernetes.io/name" = "nodebb"
      }
    }
    access_modes       = ["ReadWriteMany"]
    storage_class_name = "efs-sc"
    resources {
      requests = {
        storage = "5Gi"
      }
    }
  }
}

resource "kubernetes_deployment" "nodebb-main" {
  metadata {
    name = "nodebb-main"
  }
  spec {
    selector {
      match_labels = {
        nodebb_type = "main"
      }
    }
    replicas = 1
    template {
      metadata {
        labels = {
          app         = "nodebb"
          nodebb_type = "main"
        }
      }
      spec {
        container {
          name  = "nodebb"
          image = "${local.nodebb_docker_image}:${local.nodebb_docker_tag}"
          env_from {
            secret_ref {
              name = "nodebb-admin-secret"
            }
          }
          env_from {
            config_map_ref {
              name = "common"
            }
          }
          volume_mount {
            mount_path = "/data"
            name       = "nodebb-persistent-storage-efs"
          }

          volume_mount {
            mount_path = "/data/config.json"
            sub_path   = "config-main.json"
            name       = "nodebb-config"
            read_only  = true
          }

          port {
            container_port = 4567
          }

          resources {
            limits = {
              memory = "1Gi"
            }
            requests = {
              cpu    = "200m"
              memory = "1Gi"
            }
          }

          readiness_probe {
            http_get {
              path = "/sping"
              port = 4567
            }
            initial_delay_seconds = 5
            success_threshold     = 2
            failure_threshold     = 4
            period_seconds        = 5
            timeout_seconds       = 3
          }
        }

        volume {
          name = "nodebb-config"
          secret {
            secret_name = kubernetes_secret_v1.nodebb-config-json.metadata[0].name
          }
        }

        volume {
          name = "nodebb-persistent-storage-efs"
          persistent_volume_claim {
            claim_name = kubernetes_persistent_volume_claim_v1.efs-pvc.metadata[0].name
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment" "nodebb-replicas" {
  metadata {
    name = "nodebb-replicas"
  }
  spec {
    selector {
      match_labels = {
        nodebb_type = "replica"
      }
    }
    replicas = local.num_replicas
    template {
      metadata {
        labels = {
          name        = "nodebb-replicas"
          app         = "nodebb"
          nodebb_type = "replica"
        }
      }
      spec {
        container {
          name  = "nodebb"
          image = "${local.nodebb_docker_image}:${local.nodebb_docker_tag}"
          env_from {
            secret_ref {
              name = "nodebb-admin-secret"
            }
          }
          env_from {
            config_map_ref {
              name = "common"
            }
          }
          volume_mount {
            mount_path = "/data"
            name       = "nodebb-persistent-storage-efs"
          }

          volume_mount {
            mount_path = "/data/config.json"
            sub_path   = "config-replica.json"
            name       = "nodebb-config"
            read_only  = true
          }

          resources {
            limits = {
              memory = "1Gi"
            }
            requests = {
              cpu    = "200m"
              memory = "1Gi"
            }
          }

          readiness_probe {
            http_get {
              path = "/sping"
              port = 4567
            }
            initial_delay_seconds = 5
            success_threshold     = 2
            failure_threshold     = 4
            period_seconds        = 5
            timeout_seconds       = 3
          }

          port {
            container_port = 4567
          }
        }

        volume {
          name = "nodebb-config"
          secret {
            secret_name = kubernetes_secret_v1.nodebb-config-json.metadata[0].name
          }
        }

        volume {
          name = "nodebb-persistent-storage-efs"
          persistent_volume_claim {
            claim_name = kubernetes_persistent_volume_claim_v1.efs-pvc.metadata[0].name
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
      app         = "nodebb"
      nodebb_type = "main"
    }
  }
}

resource "kubernetes_service" "nodebb-service-replicas" {
  metadata {
    name      = "nodebb-replicas"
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
      name        = "nodebb-replicas"
      app         = "nodebb"
      nodebb_type = "replica"
    }
  }
}
