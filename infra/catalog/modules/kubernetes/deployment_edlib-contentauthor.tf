locals {
  edlib_ca_image = "ghcr.io/ndlano/edlib-contentauthor"
  edlib_ca_tag   = var.edlib_version != null ? var.edlib_version : trimspace(file("${path.module}/edlib-version.txt"))

  edlib_ca_images = { for k, v in data.docker_registry_image.edlib_ca : k => "${v.name}@${v.sha256_digest}" }

  edlib_ca_h5p_storage_claim = try(local.environment.edlib-data.contentauthor.storage, null)

  env_from_config_maps = [
    "edlib-contentauthor-config", "common"
  ]
}

data "docker_registry_image" "edlib_ca" {
  # php-/web- tags select the FPM and nginx images from the same repo.
  for_each = var.enable_edlib ? toset(["php", "web"]) : toset([])

  name = "${local.edlib_ca_image}:${each.key}-${local.edlib_ca_tag}"
}

# Referenced by name by the pod-identity association (grants S3 access).
resource "kubernetes_service_account_v1" "edlib_contentauthor" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = local.component_names.edlib_contentauthor
    namespace = "default"
  }
}

# Migrations run once per release, not per-pod: concurrent `migrate` across
# replicas races. The tag in the name makes each release a new run;
# wait_for_completion + the deployment's depends_on gate rollout on a migrated DB.
resource "kubernetes_job_v1" "edlib_contentauthor_migrate" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-contentauthor-migrate-${substr(replace(lower(local.edlib_ca_tag), "/[^a-z0-9]/", ""), 0, 16)}"
    namespace = "default"
    labels = {
      name      = "edlib-contentauthor-migrate"
      component = local.component_names.edlib_contentauthor
    }
  }

  wait_for_completion = true

  timeouts {
    create = "10m"
    update = "10m"
  }

  spec {
    backoff_limit = 3

    template {
      metadata {
        labels = {
          name      = "edlib-contentauthor-migrate"
          component = local.component_names.edlib_contentauthor
        }
      }

      spec {
        restart_policy       = "Never"
        service_account_name = kubernetes_service_account_v1.edlib_contentauthor[0].metadata[0].name

        container {
          name              = "migrate"
          image             = local.edlib_ca_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["startup.sh"]

          env_from {
            secret_ref {
              name = "edlib-contentauthor"
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor-database"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_contentauthor" {
  count = var.enable_edlib ? 1 : 0

  depends_on = [kubernetes_job_v1.edlib_contentauthor_migrate]

  metadata {
    name      = "edlib-contentauthor"
    namespace = "default"
    labels = {
      name      = local.component_names.edlib_contentauthor
      component = local.component_names.edlib_contentauthor
    }
  }

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].metadata[0].annotations["kubectl.kubernetes.io/restartedAt"],
      # Replicas are owned by the edlib-contentauthor HPA (pod_autoscaling.tf).
      spec[0].replicas,
    ]
  }

  spec {
    selector {
      match_labels = {
        name = local.component_names.edlib_contentauthor
      }
    }

    strategy {
      type = "RollingUpdate"
      rolling_update {
        max_surge       = "1"
        max_unavailable = "0"
      }
    }

    template {
      metadata {
        labels = {
          name      = local.component_names.edlib_contentauthor
          component = local.component_names.edlib_contentauthor
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_contentauthor[0].metadata[0].name

        container {
          name              = "php-fpm"
          image             = local.edlib_ca_images.php
          image_pull_policy = "IfNotPresent"

          port {
            name           = "fpm"
            container_port = 9000
            protocol       = "TCP"
          }

          volume_mount {
            name       = "edlib-logs"
            mount_path = "/app/storage/logs"
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor"
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor-database"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          # Mounted only when a PVC is set (local uses FILESYSTEM_DISK=local).
          dynamic "volume_mount" {
            for_each = local.edlib_ca_h5p_storage_claim != null ? [1] : []
            content {
              name       = "h5p-storage"
              mount_path = "/app/storage/app"
            }
          }

          resources {
            requests = {
              cpu    = "150m"
              memory = "384Mi"
            }
            limits = {
              memory = "1.5Gi"
            }
          }

          liveness_probe {
            tcp_socket {
              port = "fpm"
            }
            initial_delay_seconds = 30
            period_seconds        = 30
          }

          readiness_probe {
            tcp_socket {
              port = "fpm"
            }
            initial_delay_seconds = 5
            period_seconds        = 10
          }
        }

        container {
          name              = "nginx"
          image             = local.edlib_ca_images.web
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 80
            protocol       = "TCP"
          }

          # nginx serves H5P files via the public/h5pstorage -> storage/app
          # symlink, so it needs the same volume mounted as php-fpm.
          dynamic "volume_mount" {
            for_each = local.edlib_ca_h5p_storage_claim != null ? [1] : []
            content {
              name       = "h5p-storage"
              mount_path = "/app/storage/app"
            }
          }

          lifecycle {
            post_start {
              exec {
                command = ["sh", "-c", "mkdir -m 777 -p /var/log/nginx/healthd && ln -sf /dev/stdout /var/log/nginx/access.log && ln -sf /dev/stderr /var/log/nginx/error.log"]
              }
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor"
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor-database"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          env {
            name  = "PHP_FPM_HOST"
            value = "127.0.0.1:9000"
          }

          resources {
            requests = {
              cpu    = "20m"
              memory = "32Mi"
            }
            limits = {
              memory = "128Mi"
            }
          }

          liveness_probe {
            http_get {
              path = "/health"
              port = "http"
            }
            initial_delay_seconds = 30
            period_seconds        = 30
            timeout_seconds       = 5
          }

          readiness_probe {
            http_get {
              path = "/health"
              port = "http"
            }
            initial_delay_seconds = 5
            period_seconds        = 10
            timeout_seconds       = 5
          }
        }
        volume {
          name = "edlib-logs"
          empty_dir {}
        }

        dynamic "volume" {
          for_each = local.edlib_ca_h5p_storage_claim != null ? [1] : []
          content {
            name = "h5p-storage"
            persistent_volume_claim {
              claim_name = local.edlib_ca_h5p_storage_claim
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_contentauthor_worker" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-contentauthor-worker"
    namespace = "default"
    labels = {
      name      = "edlib-contentauthor-worker"
      component = local.component_names.edlib_contentauthor
    }
  }

  lifecycle {
    ignore_changes = [
      spec[0].template[0].metadata[0].annotations,
      spec[0].template[0].metadata[0].annotations["kubectl.kubernetes.io/restartedAt"],
      # Replicas are owned by the edlib-contentauthor-worker HPA (pod_autoscaling.tf).
      spec[0].replicas,
    ]
  }


  spec {
    selector {
      match_labels = {
        name = "edlib-contentauthor-worker"
      }
    }

    template {
      metadata {
        labels = {
          name      = "edlib-contentauthor-worker"
          component = local.component_names.edlib_contentauthor
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_contentauthor[0].metadata[0].name

        container {
          name              = "worker"
          image             = local.edlib_ca_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["php", "artisan", "queue:work", "--tries=3", "--timeout=120"]

          env_from {
            secret_ref {
              name = "edlib-contentauthor"
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor-database"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          resources {
            requests = {
              cpu    = "50m"
              memory = "256Mi"
            }
            limits = {
              memory = "768Mi"
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_contentauthor_scheduler" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-contentauthor-scheduler"
    namespace = "default"
    labels = {
      name      = "edlib-contentauthor-scheduler"
      component = local.component_names.edlib_contentauthor
    }
  }

  lifecycle {
    ignore_changes = [
      spec[0].template[0].metadata[0].annotations,
      spec[0].template[0].metadata[0].annotations["kubectl.kubernetes.io/restartedAt"],
    ]
  }

  spec {
    replicas = 1

    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        name = "edlib-contentauthor-scheduler"
      }
    }

    template {
      metadata {
        labels = {
          name      = "edlib-contentauthor-scheduler"
          component = local.component_names.edlib_contentauthor
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_contentauthor[0].metadata[0].name

        container {
          name              = "scheduler"
          image             = local.edlib_ca_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["php", "artisan", "schedule:work"]

          env_from {
            secret_ref {
              name = "edlib-contentauthor"
            }
          }

          env_from {
            secret_ref {
              name = "edlib-contentauthor-database"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          resources {
            requests = {
              cpu    = "20m"
              memory = "128Mi"
            }
            limits = {
              memory = "256Mi"
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "edlib_contentauthor" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = local.component_names.edlib_contentauthor
    namespace = "default"
    labels = {
      name      = local.component_names.edlib_contentauthor
      component = local.component_names.edlib_contentauthor
    }
  }

  spec {
    type = "ClusterIP"
    selector = {
      name = local.component_names.edlib_contentauthor
    }
    port {
      name        = "http"
      port        = 80
      target_port = "http"
      protocol    = "TCP"
    }
  }
}

# Skipped in local: min_available=1 on a single replica blocks node drains.
resource "kubernetes_pod_disruption_budget_v1" "edlib_contentauthor" {
  count = var.enable_edlib && var.env_name != "local" ? 1 : 0

  metadata {
    name      = "edlib-contentauthor"
    namespace = "default"
    labels = {
      name = local.component_names.edlib_contentauthor
    }
  }

  spec {
    min_available = 1
    selector {
      match_labels = {
        name = local.component_names.edlib_contentauthor
      }
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "edlib_contentauthor_worker" {
  count = var.enable_edlib && var.env_name != "local" ? 1 : 0

  metadata {
    name      = "edlib-contentauthor-worker"
    namespace = "default"
    labels = {
      name = "edlib-contentauthor-worker"
    }
  }

  spec {
    min_available = 1
    selector {
      match_labels = {
        name = "edlib-contentauthor-worker"
      }
    }
  }
}
