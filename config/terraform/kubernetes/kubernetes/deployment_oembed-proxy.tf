resource "kubernetes_deployment_v1" "oembed_proxy" {
  count = local.deployment_count
  metadata {
    name      = "oembed-proxy"
    namespace = "default"
    labels = {
      component = "oembed-proxy"
      name      = "oembed-proxy"
    }
  }

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].spec[0].container[0].image,
    ]
  }

  spec {
    revision_history_limit = 50

    selector {
      match_labels = {
        name = "oembed-proxy"
      }
    }

    template {
      metadata {
        labels = {
          component = "oembed-proxy"
          name      = "oembed-proxy"
        }
      }

      spec {
        container {
          name  = "oembed-proxy"
          image = local.component_images["oembed-proxy"]

          port {
            name           = "http"
            container_port = 80
          }

          resources {
            limits   = local.kubernetes_resources["oembed-proxy"].limits
            requests = local.kubernetes_resources["oembed-proxy"].requests
          }

          env_from {
            config_map_ref {
              name = "common"
            }
          }

          startup_probe {
            http_get {
              path = "/health/liveness"
              port = 80
            }
            failure_threshold = 120
            period_seconds    = 5
            timeout_seconds   = 5
          }

          liveness_probe {
            http_get {
              path = "/health/liveness"
              port = 80
            }
            failure_threshold = 4
            period_seconds    = 30
            timeout_seconds   = 15
          }

          readiness_probe {
            http_get {
              path = "/health/readiness"
              port = 80
            }
            success_threshold = 2
            failure_threshold = 1
            period_seconds    = 30
            timeout_seconds   = 5
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "oembed_proxy" {
  count = local.deployment_service_count
  metadata {
    name      = "oembed-proxy"
    namespace = "default"
    labels = {
      component          = "oembed-proxy"
      name               = "oembed-proxy"
      prometheus-enabled = "true"
    }
  }

  spec {
    selector = {
      component = "oembed-proxy"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = "http"
    }
  }
}

resource "kubernetes_pod_disruption_budget_v1" "oembed_proxy" {
  metadata {
    name      = "oembed-proxy"
    namespace = "default"
    labels = {
      name = "oembed-proxy"
    }
  }

  spec {
    min_available = 1

    selector {
      match_labels = {
        name = "oembed-proxy"
      }
    }
  }
}
