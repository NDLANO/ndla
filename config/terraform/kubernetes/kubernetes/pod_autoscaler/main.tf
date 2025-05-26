locals {
  min_replicas = lookup(lookup(var.replica_override_map, var.service_name, {}), "min", 2)
  max_replicas = lookup(lookup(var.replica_override_map, var.service_name, {}), "max", 6)
}

data "kubernetes_service" "kubeservice" {
  metadata {
    name = var.service_name
  }
}

resource "kubernetes_horizontal_pod_autoscaler_v2" "kubepodautoscaler" {
  count = data.kubernetes_service.kubeservice.spec == null ? 0 : 1
  metadata {
    name = "${var.service_name}-autoscaler"
  }

  spec {
    max_replicas = local.max_replicas
    min_replicas = local.min_replicas

    dynamic "metric" {
      for_each = var.target_memory_avg_val == null ? [] : [1]
      content {
        type = "Resource"
        resource {
          name = "memory"

          target {
            type          = "AverageValue"
            average_value = var.target_memory_avg_val
          }
        }
      }
    }

    dynamic "metric" {
      for_each = var.target_cpu_avg_val == null ? [] : [1]
      content {
        type = "Resource"
        resource {
          name = "cpu"
          target {
            type          = "AverageValue"
            average_value = var.target_cpu_avg_val
          }
        }
      }
    }

    dynamic "metric" {
      for_each = var.target_cpu_util == null ? [] : [1]
      content {
        type = "Resource"
        resource {
          name = "cpu"
          target {
            type                = "Utilization"
            average_utilization = var.target_cpu_util
          }
        }
      }
    }


    scale_target_ref {
      api_version = "apps/v1"
      kind        = "Deployment"
      name        = var.deployment_name == null ? data.kubernetes_service.kubeservice.spec.0.selector.name : var.deployment_name
    }
  }
}
