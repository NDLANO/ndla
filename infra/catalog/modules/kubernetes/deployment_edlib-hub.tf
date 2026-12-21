locals {
  edlib_hub_image = "ghcr.io/ndlano/edlib-hub"
  edlib_hub_tag   = var.edlib_version != null ? var.edlib_version : trimspace(file("${path.module}/edlib-version.txt"))

  edlib_hub_images = { for k, v in data.docker_registry_image.edlib_hub : k => "${v.name}@${v.sha256_digest}" }

  edlib_hub_db_env = [
    { name = "DB_HOST", secret = "edlib-hub-database", key = "META_SERVER" },
    { name = "DB_PORT", secret = "edlib-hub-database", key = "META_PORT" },
    { name = "DB_SCHEMA", secret = "edlib-hub-database", key = "META_SCHEMA" },
    { name = "DB_DATABASE", secret = "edlib-hub-database", key = "META_RESOURCE" },
    { name = "DB_USERNAME", secret = "edlib-hub-database", key = "META_USER_NAME" },
    { name = "DB_PASSWORD", secret = "edlib-hub-database", key = "META_PASSWORD" },
  ]

  hub_env_from_config_maps = [
    "edlib-hub-config", "common"
  ]
}

data "docker_registry_image" "edlib_hub" {
  # php-/web- tags select the FPM and nginx images from the same repo.
  for_each = var.enable_edlib ? toset(["php", "web"]) : toset([])

  name = "${local.edlib_hub_image}:${each.key}-${local.edlib_hub_tag}"
}

# Referenced by name by the pod-identity association (grants S3 access).
resource "kubernetes_service_account_v1" "edlib_hub" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-hub"
    namespace = "default"
  }
}

# Migrations run once per release, not per-pod: concurrent `migrate` across
# replicas races. The tag in the name makes each release a new run;
# wait_for_completion + the deployment's depends_on gate rollout on a migrated DB.
resource "kubernetes_job_v1" "edlib_hub_migrate" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-hub-migrate-${substr(replace(lower(local.edlib_hub_tag), "/[^a-z0-9]/", ""), 0, 16)}"
    namespace = "default"
    labels = {
      name      = "edlib-hub-migrate"
      component = local.component_names.edlib_hub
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
          name      = "edlib-hub-migrate"
          component = local.component_names.edlib_hub
        }
      }

      spec {
        restart_policy       = "Never"
        service_account_name = kubernetes_service_account_v1.edlib_hub[0].metadata[0].name

        container {
          name              = "migrate"
          image             = local.edlib_hub_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["startup.sh"]

          env_from {
            secret_ref {
              name = "edlib-hub"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.hub_env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env" {
            for_each = local.edlib_hub_db_env
            content {
              name = env.value.name
              value_from {
                secret_key_ref {
                  name = env.value.secret
                  key  = env.value.key
                }
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_hub" {
  count = var.enable_edlib ? 1 : 0

  depends_on = [kubernetes_job_v1.edlib_hub_migrate]

  metadata {
    name      = "edlib-hub"
    namespace = "default"
    labels = {
      name      = local.component_names.edlib_hub
      component = local.component_names.edlib_hub
    }
  }

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].metadata[0].annotations["kubectl.kubernetes.io/restartedAt"],
      # Replicas are owned by the edlib-hub HPA (pod_autoscaling.tf).
      spec[0].replicas,
    ]
  }

  spec {
    selector {
      match_labels = {
        name = "edlib-hub"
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
          name      = local.component_names.edlib_hub
          component = local.component_names.edlib_hub
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_hub[0].metadata[0].name

        container {
          name              = "php-fpm"
          image             = local.edlib_hub_images.php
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
              name = "edlib-hub"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.hub_env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env" {
            for_each = local.edlib_hub_db_env
            content {
              name = env.value.name
              value_from {
                secret_key_ref {
                  name = env.value.secret
                  key  = env.value.key
                }
              }
            }
          }

          resources {
            requests = {
              cpu    = "100m"
              memory = "256Mi"
            }
            limits = {
              memory = "1Gi"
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
          image             = local.edlib_hub_images.web
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 80
            protocol       = "TCP"
          }

          lifecycle {
            post_start {
              exec {
                command = ["sh", "-c", "mkdir -m 777 -p /var/log/nginx/healthd && ln -sf /dev/stdout /var/log/nginx/access.log && ln -sf /dev/stderr /var/log/nginx/error.log"]
              }
            }
          }

          dynamic "env_from" {
            for_each = local.hub_env_from_config_maps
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
              path = "/up"
              port = "http"
            }
            initial_delay_seconds = 30
            period_seconds        = 30
            timeout_seconds       = 5
          }

          readiness_probe {
            http_get {
              path = "/up"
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
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_hub_worker" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-hub-worker"
    namespace = "default"
    labels = {
      name      = "edlib-hub-worker"
      component = local.component_names.edlib_hub
    }
  }

  lifecycle {
    ignore_changes = [
      spec[0].template[0].metadata[0].annotations,
      # Replicas are owned by the edlib-hub-worker HPA (pod_autoscaling.tf).
      spec[0].replicas,
    ]
  }

  spec {
    selector {
      match_labels = {
        name = "edlib-hub-worker"
      }
    }

    template {
      metadata {
        labels = {
          name      = "edlib-hub-worker"
          component = local.component_names.edlib_hub
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_hub[0].metadata[0].name

        container {
          name              = "worker"
          image             = local.edlib_hub_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["php", "artisan", "queue:work", "--tries=3", "--timeout=120"]

          env_from {
            secret_ref {
              name = "edlib-hub"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.hub_env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env" {
            for_each = local.edlib_hub_db_env
            content {
              name = env.value.name
              value_from {
                secret_key_ref {
                  name = env.value.secret
                  key  = env.value.key
                }
              }
            }
          }

          resources {
            requests = {
              cpu    = "50m"
              memory = "192Mi"
            }
            limits = {
              memory = "512Mi"
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_deployment_v1" "edlib_hub_scheduler" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-hub-scheduler"
    namespace = "default"
    labels = {
      name      = "edlib-hub-scheduler"
      component = local.component_names.edlib_hub
    }
  }

  lifecycle {
    ignore_changes = [
      spec[0].template[0].metadata[0].annotations,
    ]
  }

  spec {
    replicas = 1

    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        name = "edlib-hub-scheduler"
      }
    }

    template {
      metadata {
        labels = {
          name      = "edlib-hub-scheduler"
          component = local.component_names.edlib_hub
        }
      }

      spec {
        service_account_name = kubernetes_service_account_v1.edlib_hub[0].metadata[0].name

        container {
          name              = "scheduler"
          image             = local.edlib_hub_images.php
          image_pull_policy = "IfNotPresent"
          command           = ["php", "artisan", "schedule:work"]

          env_from {
            secret_ref {
              name = "edlib-hub"
            }
          }

          env_from {
            config_map_ref {
              name = "edlib-valkey-config"
            }
          }

          dynamic "env_from" {
            for_each = local.hub_env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env" {
            for_each = local.edlib_hub_db_env
            content {
              name = env.value.name
              value_from {
                secret_key_ref {
                  name = env.value.secret
                  key  = env.value.key
                }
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

resource "kubernetes_service_v1" "edlib_hub" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = local.component_names.edlib_hub
    namespace = "default"
    labels = {
      component = local.component_names.edlib_hub
      name      = local.component_names.edlib_hub
    }
  }

  spec {
    type = "ClusterIP"
    selector = {
      name = local.component_names.edlib_hub
    }
    port {
      name        = "http"
      port        = 80
      target_port = "http"
      protocol    = "TCP"
    }
  }
}

resource "kubernetes_service_v1" "edlib" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = local.component_names.edlib
    namespace = "default"
    labels = {
      component = local.component_names.edlib_hub
      name      = local.component_names.edlib_hub
    }
  }

  spec {
    type = "ClusterIP"
    selector = {
      name = local.component_names.edlib_hub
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
resource "kubernetes_pod_disruption_budget_v1" "edlib_hub" {
  count = var.enable_edlib && var.env_name != "local" ? 1 : 0

  metadata {
    name      = "edlib-hub"
    namespace = "default"
    labels = {
      name = local.component_names.edlib_hub
    }
  }

  spec {
    min_available = 1
    selector {
      match_labels = {
        name = local.component_names.edlib_hub
      }
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "edlib_hub_worker" {
  count = var.enable_edlib && var.env_name != "local" ? 1 : 0

  metadata {
    name      = "edlib-hub-worker"
    namespace = "default"
    labels = {
      name = "edlib-hub-worker"
    }
  }

  spec {
    min_available = 1
    selector {
      match_labels = {
        name = "edlib-hub-worker"
      }
    }
  }
}
