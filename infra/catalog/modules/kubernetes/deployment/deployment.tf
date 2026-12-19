terraform {
  required_providers {
    kubernetes = {
      source = "hashicorp/kubernetes"
    }
  }
}

locals {
  metadata_labels = {
    component = var.component
    name      = var.name
  }

  selector_labels = {
    name = var.name
  }

  template_labels = local.metadata_labels
  container_name  = coalesce(var.container_name, var.name)
  primary_port    = var.ports[0].container_port

  template_annotations = var.instrumentation_inject == null ? {} : {
    "instrumentation.opentelemetry.io/inject-${var.instrumentation_inject}" = "true"
  }

  default_startup_probe = {
    path                  = "/health/liveness"
    port                  = local.primary_port
    failure_threshold     = 120
    period_seconds        = 5
    timeout_seconds       = 5
    initial_delay_seconds = null
  }

  default_liveness_probe = {
    path                  = "/health/liveness"
    port                  = local.primary_port
    failure_threshold     = 4
    period_seconds        = 30
    timeout_seconds       = 15
    initial_delay_seconds = null
  }

  default_readiness_probe = {
    path                  = "/health/readiness"
    port                  = local.primary_port
    success_threshold     = 2
    failure_threshold     = 1
    period_seconds        = 5
    timeout_seconds       = 5
    initial_delay_seconds = null
  }

  startup_probe = var.startup_probe == null ? local.default_startup_probe : {
    path                  = coalesce(var.startup_probe.path, local.default_startup_probe.path)
    port                  = coalesce(var.startup_probe.port, local.default_startup_probe.port)
    failure_threshold     = coalesce(var.startup_probe.failure_threshold, local.default_startup_probe.failure_threshold)
    period_seconds        = coalesce(var.startup_probe.period_seconds, local.default_startup_probe.period_seconds)
    timeout_seconds       = coalesce(var.startup_probe.timeout_seconds, local.default_startup_probe.timeout_seconds)
    initial_delay_seconds = var.startup_probe.initial_delay_seconds != null ? var.startup_probe.initial_delay_seconds : local.default_startup_probe.initial_delay_seconds
  }

  liveness_probe = var.liveness_probe == null ? local.default_liveness_probe : {
    path                  = coalesce(var.liveness_probe.path, local.default_liveness_probe.path)
    port                  = coalesce(var.liveness_probe.port, local.default_liveness_probe.port)
    failure_threshold     = coalesce(var.liveness_probe.failure_threshold, local.default_liveness_probe.failure_threshold)
    period_seconds        = coalesce(var.liveness_probe.period_seconds, local.default_liveness_probe.period_seconds)
    timeout_seconds       = coalesce(var.liveness_probe.timeout_seconds, local.default_liveness_probe.timeout_seconds)
    initial_delay_seconds = var.liveness_probe.initial_delay_seconds != null ? var.liveness_probe.initial_delay_seconds : local.default_liveness_probe.initial_delay_seconds
  }

  readiness_probe = var.readiness_probe == null ? local.default_readiness_probe : {
    path                  = coalesce(var.readiness_probe.path, local.default_readiness_probe.path)
    port                  = coalesce(var.readiness_probe.port, local.default_readiness_probe.port)
    success_threshold     = coalesce(var.readiness_probe.success_threshold, local.default_readiness_probe.success_threshold)
    failure_threshold     = coalesce(var.readiness_probe.failure_threshold, local.default_readiness_probe.failure_threshold)
    period_seconds        = coalesce(var.readiness_probe.period_seconds, local.default_readiness_probe.period_seconds)
    timeout_seconds       = coalesce(var.readiness_probe.timeout_seconds, local.default_readiness_probe.timeout_seconds)
    initial_delay_seconds = var.readiness_probe.initial_delay_seconds != null ? var.readiness_probe.initial_delay_seconds : local.default_readiness_probe.initial_delay_seconds
  }
}

resource "kubernetes_service_account_v1" "this" {
  count = var.create_service_account ? 1 : 0
  metadata {
    name      = var.service_account_name
    namespace = var.namespace
  }
}

resource "kubernetes_deployment_v1" "this" {
  metadata {
    name      = var.name
    namespace = var.namespace
    labels    = local.metadata_labels
  }

  wait_for_rollout = var.env_name != "local"

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].template[0].spec[0].container[0].image,
      spec[0].template[0].metadata[0].annotations["kubectl.kubernetes.io/restartedAt"]
    ]
  }

  spec {
    revision_history_limit = 50

    selector {
      match_labels = local.selector_labels
    }

    template {
      metadata {
        labels      = local.template_labels
        annotations = local.template_annotations
      }

      spec {
        service_account_name = var.create_service_account ? kubernetes_service_account_v1.this[0].metadata[0].name : var.service_account_name

        container {
          name  = local.container_name
          image = var.image

          dynamic "port" {
            for_each = var.ports
            content {
              name           = try(port.value.name, null)
              container_port = port.value.container_port
            }
          }

          dynamic "resources" {
            for_each = var.resources == null ? [] : [var.resources]
            content {
              limits   = try(resources.value.limits, null)
              requests = try(resources.value.requests, null)
            }
          }

          dynamic "env_from" {
            for_each = var.env_from_config_maps
            content {
              config_map_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env_from" {
            for_each = var.env_from_secrets
            content {
              secret_ref {
                name = env_from.value
              }
            }
          }

          dynamic "env_from" {
            for_each = var.env_from_prefixed
            content {
              prefix = env_from.value.prefix

              dynamic "config_map_ref" {
                for_each = env_from.value.config_map == null ? [] : [env_from.value.config_map]
                content {
                  name = config_map_ref.value
                }
              }

              dynamic "secret_ref" {
                for_each = env_from.value.secret == null ? [] : [env_from.value.secret]
                content {
                  name = secret_ref.value
                }
              }
            }
          }

          env {
            name  = "OTEL_SERVICE_NAME"
            value = var.name
          }

          dynamic "env" {
            for_each = var.env
            content {
              name  = env.value.name
              value = try(env.value.value, null)

              dynamic "value_from" {
                for_each = try(env.value.value_from_secret, null) == null ? [] : [env.value.value_from_secret]
                content {
                  secret_key_ref {
                    name = value_from.value.name
                    key  = value_from.value.key
                  }
                }
              }
            }
          }

          startup_probe {
            http_get {
              path = local.startup_probe.path
              port = local.startup_probe.port
            }
            failure_threshold     = local.startup_probe.failure_threshold
            period_seconds        = local.startup_probe.period_seconds
            timeout_seconds       = local.startup_probe.timeout_seconds
            initial_delay_seconds = try(local.startup_probe.initial_delay_seconds, null)
          }

          liveness_probe {
            http_get {
              path = local.liveness_probe.path
              port = local.liveness_probe.port
            }
            failure_threshold     = local.liveness_probe.failure_threshold
            period_seconds        = local.liveness_probe.period_seconds
            timeout_seconds       = local.liveness_probe.timeout_seconds
            initial_delay_seconds = try(local.liveness_probe.initial_delay_seconds, null)
          }

          readiness_probe {
            http_get {
              path = local.readiness_probe.path
              port = local.readiness_probe.port
            }
            success_threshold     = local.readiness_probe.success_threshold
            failure_threshold     = local.readiness_probe.failure_threshold
            period_seconds        = local.readiness_probe.period_seconds
            timeout_seconds       = local.readiness_probe.timeout_seconds
            initial_delay_seconds = try(local.readiness_probe.initial_delay_seconds, null)
          }

          lifecycle {
            pre_stop {
              exec {
                command = ["sleep", "7"]
              }
            }
          }
        }
      }
    }
  }
}
