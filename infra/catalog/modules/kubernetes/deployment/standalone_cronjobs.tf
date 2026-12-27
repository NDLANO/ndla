locals {
  standalone_cronjob_names = {
    for job in keys(var.standalone_cronjobs) : job => "${var.name}-${job}-job"
  }

  # Must not match the selectors of the deployment, service or PDB, so job pods don't receive traffic.
  # `ndla deploy` updates the image of CronJobs labeled `companion_of` along with the deployment.
  standalone_cronjob_labels = {
    for job, name in local.standalone_cronjob_names : job => {
      component    = name
      relates_to   = var.name
      companion_of = var.name
    }
  }
}

resource "kubernetes_cron_job_v1" "standalone" {
  for_each = var.standalone_cronjobs

  lifecycle {
    ignore_changes = [
      metadata[0].annotations["kubernetes.io/change-cause"],
      spec[0].job_template[0].spec[0].template[0].spec[0].container[0].image,
      spec[0].job_template[0].spec[0].template[0].metadata[0].annotations
    ]
  }

  metadata {
    name      = local.standalone_cronjob_names[each.key]
    namespace = var.namespace
    labels    = local.standalone_cronjob_labels[each.key]
  }

  spec {
    schedule                      = each.value.schedule
    concurrency_policy            = "Forbid"
    successful_jobs_history_limit = 1
    suspend                       = var.env_name == "local"

    job_template {
      metadata {
        labels = local.standalone_cronjob_labels[each.key]
      }

      spec {
        active_deadline_seconds = each.value.active_deadline_seconds

        template {
          metadata {
            labels      = local.standalone_cronjob_labels[each.key]
            annotations = local.template_annotations
          }

          spec {
            restart_policy       = "Never"
            service_account_name = local.service_account_name

            container {
              name = local.standalone_cronjob_names[each.key]
              # The deployed image rather than `var.image`, so a new CronJob doesn't run another version until the next deploy
              image = kubernetes_deployment_v1.this.spec[0].template[0].spec[0].container[0].image

              dynamic "resources" {
                for_each = each.value.resources == null && var.resources == null ? [] : [1]
                content {
                  limits   = try(each.value.resources.limits, var.resources.limits, null)
                  requests = try(each.value.resources.requests, var.resources.requests, null)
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
                for_each = concat(var.env_from_secrets, each.value.env_from_secrets)
                content {
                  secret_ref {
                    name = env_from.value
                  }
                }
              }

              env {
                name  = "OTEL_SERVICE_NAME"
                value = local.standalone_cronjob_names[each.key]
              }

              env {
                name  = "STANDALONE_JOB"
                value = each.key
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

              dynamic "env" {
                for_each = each.value.env
                content {
                  name  = env.value.name
                  value = env.value.value
                }
              }
            }
          }
        }
      }
    }
  }
}
