locals {
  matomo_namespace = "default"
  matomo_zone      = "eu-west-1a"
}

module "matomo-mysql" {
  source = "../database"

  name     = "matomo"
  env_name = var.env_name

  subnet_ids        = var.db_vpc_private_subnets
  security_group_id = var.db_eks_worker_security_group_id

  instance_class       = lookup(var.db_components, "matomo_instance_type", "db.t3.micro")
  alarms_sns_topic_arn = var.db_alarms_sns_topic_arn

  port = "3306"

  engine               = "mysql"
  engine_version       = "8.0.23"
  db_family            = "mysql8.0"
  major_engine_version = "8.0"
}

resource "kubernetes_config_map" "matomo-configmap" {
  metadata {
    name      = "matomo-config"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }

  data = {
    "nginx.conf" = file("${path.module}/nginx.conf")
  }
}

resource "aws_ebs_volume" "matomo-persistent-volume" {
  tags = {
    Name = "${var.env_name}-matomo-persistent-volume"
  }
  type                 = "gp2"
  size                 = 30
  availability_zone    = local.matomo_zone
  multi_attach_enabled = false
}

resource "kubernetes_deployment" "matomo-deployment" {
  metadata {
    name      = "matomo-deployment"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }
  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "matomo"
      }
    }
    template {
      metadata {
        namespace = local.matomo_namespace
        labels = {
          app = "matomo"
        }
      }
      spec {
        // This affinity block is required so we only deploy pods on
        // nodes that is in the same zone as the persistent volume.
        affinity {
          node_affinity {
            required_during_scheduling_ignored_during_execution {
              node_selector_term {
                match_expressions {
                  key      = "topology.kubernetes.io/zone"
                  operator = "In"
                  values   = [local.matomo_zone]
                }
              }
            }
          }
        }

        container {
          name              = "matomo-nginx"
          image             = "nginx:alpine"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 80
            protocol       = "TCP"
          }

          volume_mount {
            mount_path = "/config"
            name       = "config"
          }
          volume_mount {
            mount_path = "/var/www/html"
            name       = "html-vol"
          }

          command = ["nginx", "-g", "daemon off;", "-c", "/config/nginx.conf"]
        }

        container {
          name              = "matomo"
          image             = "matomo:4.5-fpm-alpine"
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 9000
            protocol       = "TCP"
          }

          volume_mount {
            mount_path = "/var/www/html"
            name       = "html-vol"
          }

          env {
            name  = "MATOMO_DATABASE_HOST"
            value = module.matomo-mysql.database-details["host"]
          }
          env {
            name  = "MATOMO_DATABASE_ADAPTER"
            value = "mysql"
          }
          env {
            name  = "MATOMO_DATABASE_TABLES_PREFIX"
            value = "matomo_"
          }
          env {
            name  = "MATOMO_DATABASE_USERNAME"
            value = module.matomo-mysql.database-details["user"]
          }
          env {
            name  = "MATOMO_DATABASE_PASSWORD"
            value = module.matomo-mysql.database-details["password"]
          }
          env {
            name  = "MATOMO_DATABASE_DBNAME"
            value = module.matomo-mysql.database-details["database"]
          }
        }

        volume {
          name = "config"
          config_map {
            name = kubernetes_config_map.matomo-configmap.metadata[0].name
          }
        }

        volume {
          name = "html-vol"
          aws_elastic_block_store {
            volume_id = aws_ebs_volume.matomo-persistent-volume.id
            fs_type   = "ext4"
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "matomo-service" {
  metadata {
    name      = "matomo"
    namespace = local.matomo_namespace
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "matomo"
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
      app = "matomo"
    }
  }
}
