locals {
  # renovate: datasource=docker depName=getmeili/meilisearch
  edlib_meilisearch_version    = "v1.60.2"
  edlib_meilisearch_image      = "getmeili/meilisearch:${local.edlib_meilisearch_version}"
  edlib_meilisearch_zone       = try(local.environment.edlib-data.meilisearch.availability_zone, null)
  edlib_meilisearch_volume_id  = try(local.environment.edlib-data.meilisearch.volume_id, null)
  edlib_meilisearch_master_key = try(local.environment.edlib-data.meilisearch.master_key, null)
}

resource "kubernetes_secret" "edlib_meilisearch" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-meilisearch"
    namespace = "default"
  }

  data = {
    MEILI_MASTER_KEY = local.edlib_meilisearch_master_key
  }
}

resource "kubernetes_deployment" "edlib_meilisearch" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-meilisearch"
    namespace = "default"
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "edlib-meilisearch"
      name                           = "edlib-meilisearch"
      component                      = "edlib-meilisearch"
    }
  }

  spec {
    replicas = 1

    # Recreate, not RollingUpdate: the EBS volume can't attach to two pods.
    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        name = "edlib-meilisearch"
      }
    }

    template {
      metadata {
        labels = {
          app       = "edlib-meilisearch"
          name      = "edlib-meilisearch"
          component = "edlib-meilisearch"
        }
      }

      spec {
        # Pin pod to the AZ holding the EBS volume.
        dynamic "affinity" {
          for_each = local.edlib_meilisearch_zone != "" ? [1] : []
          content {
            node_affinity {
              required_during_scheduling_ignored_during_execution {
                node_selector_term {
                  match_expressions {
                    key      = "topology.kubernetes.io/zone"
                    operator = "In"
                    values   = [local.edlib_meilisearch_zone]
                  }
                }
              }
            }
          }
        }

        container {
          name              = "meilisearch"
          image             = local.edlib_meilisearch_image
          image_pull_policy = "IfNotPresent"

          port {
            name           = "http"
            container_port = 7700
            protocol       = "TCP"
          }

          env {
            name  = "MEILI_ENV"
            value = var.env_name == "prod" ? "production" : "development"
          }

          env {
            name  = "MEILI_NO_ANALYTICS"
            value = "true"
          }

          env {
            name  = "MEILI_DB_PATH"
            value = "/meili_data/data.ms"
          }

          env {
            name  = "MEILI_DUMP_DIR"
            value = "/meili_data/dumps"
          }

          # Migrates the database in place when the version is bumped, instead of failing to start.
          env {
            name  = "MEILI_UPGRADE_DB"
            value = "true"
          }

          env_from {
            secret_ref {
              name = kubernetes_secret.edlib_meilisearch[0].metadata[0].name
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
            http_get {
              path = "/health"
              port = "http"
            }
            initial_delay_seconds = 30
            period_seconds        = 30
          }

          readiness_probe {
            http_get {
              path = "/health"
              port = "http"
            }
            initial_delay_seconds = 5
            period_seconds        = 10
          }

          volume_mount {
            mount_path = "/meili_data"
            name       = "meili-data"
          }
        }

        dynamic "volume" {
          for_each = [1]
          content {
            name = "meili-data"

            dynamic "aws_elastic_block_store" {
              for_each = local.edlib_meilisearch_volume_id != null && local.edlib_meilisearch_volume_id != "" ? [1] : []
              content {
                volume_id = local.edlib_meilisearch_volume_id
                fs_type   = "ext4"
              }
            }

            dynamic "persistent_volume_claim" {
              for_each = local.edlib_meilisearch_volume_id == null || local.edlib_meilisearch_volume_id == "" ? [1] : []
              content {
                claim_name = "meilisearch"
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "edlib_meilisearch" {
  count = var.enable_edlib ? 1 : 0

  metadata {
    name      = "edlib-meilisearch"
    namespace = "default"
    labels = {
      "app.kubernetes.io/managed-by" = "Terraform"
      app                            = "edlib-meilisearch"
      name                           = "edlib-meilisearch"
    }
  }

  spec {
    type = "ClusterIP"
    selector = {
      name = "edlib-meilisearch"
    }
    port {
      name        = "http"
      port        = 7700
      target_port = "http"
      protocol    = "TCP"
    }
  }
}
