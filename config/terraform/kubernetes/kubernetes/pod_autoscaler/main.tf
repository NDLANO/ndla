variable "service_name" {
  description = "Name of service, must match a kubernetes service deployed in the cluster, used to find scale_target_ref and naming"
  type        = string
}

variable "target_cpu_util" {
  description = "Target average cpu utilization. Ex: '50'"
  type        = string
  default     = null
}

variable "target_cpu_avg_val" {
  description = "Target average cpu usage. Ex: '1'"
  type        = string
  default     = null
}

variable "target_memory_avg_val" {
  description = "Target average memory usage. Ex: '500Mi'"
  type        = string
}

variable "replica_override_map" {
  type        = map(map(number))
  description = "A map containing overriding replica settings for all components, key is component name and value is map with min and max values"
}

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
      name        = data.kubernetes_service.kubeservice.spec.0.selector.name
    }
  }
}
