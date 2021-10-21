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
  engine_version       = "8.0.20"
  db_family            = "mysql8.0"
  major_engine_version = "8.0"
}


resource "kubernetes_namespace" "matomo-namespace" {
  metadata {
    name = "matomo"
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
    }
  }
}

locals {
  matomo_namespace = "default"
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

        container {
          name              = "matomo-nginx"
          image             = "nginx:alpine"
          image_pull_policy = "IfNotPresent"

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
            name       = "html-files"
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
            name       = "html-files"
          }
        }

        volume {
          name = "config"
          config_map {
            name = kubernetes_config_map.matomo-configmap.metadata[0].name
          }
        }

        volume {
          name = "html-files"
          empty_dir {}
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
