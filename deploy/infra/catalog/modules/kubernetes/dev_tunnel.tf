locals {
  dev_tunnel_count = var.enable_dev_tunnel ? 1 : 0
  dev_tunnel_name  = "ndla-dev-tunnel"
}

# `ndla dev tunnel` points a component's Service at a tunnel pod while a session runs. The pod points it back when
# the session ends. The janitor below does so for sessions that ended without it, e.g. when their node was lost.
resource "kubernetes_service_account_v1" "dev_tunnel" {
  count = local.dev_tunnel_count
  metadata {
    name      = local.dev_tunnel_name
    namespace = "default"
  }
}

resource "kubernetes_role_v1" "dev_tunnel" {
  count = local.dev_tunnel_count
  metadata {
    name      = local.dev_tunnel_name
    namespace = "default"
  }
  rule {
    api_groups = [""]
    resources  = ["services"]
    verbs      = ["get", "list", "patch"]
  }
  rule {
    api_groups = ["batch"]
    resources  = ["jobs"]
    verbs      = ["get"]
  }
}

resource "kubernetes_role_binding_v1" "dev_tunnel" {
  count = local.dev_tunnel_count
  metadata {
    name      = local.dev_tunnel_name
    namespace = "default"
  }
  role_ref {
    api_group = "rbac.authorization.k8s.io"
    kind      = "Role"
    name      = kubernetes_role_v1.dev_tunnel[0].metadata[0].name
  }
  subject {
    kind      = "ServiceAccount"
    name      = kubernetes_service_account_v1.dev_tunnel[0].metadata[0].name
    namespace = "default"
  }
}

resource "kubernetes_cron_job_v1" "dev_tunnel_janitor" {
  count = local.dev_tunnel_count
  metadata {
    name      = "${local.dev_tunnel_name}-janitor"
    namespace = "default"
  }

  spec {
    schedule                      = "* * * * *"
    concurrency_policy            = "Forbid"
    successful_jobs_history_limit = 0
    failed_jobs_history_limit     = 1

    job_template {
      metadata {}
      spec {
        backoff_limit              = 0
        active_deadline_seconds    = 50
        ttl_seconds_after_finished = 600

        template {
          metadata {}
          spec {
            service_account_name = kubernetes_service_account_v1.dev_tunnel[0].metadata[0].name
            restart_policy       = "Never"

            container {
              name    = "janitor"
              image   = "alpine/k8s:1.36.7"
              command = ["/bin/sh", "-c"]
              args = [<<-EOT
                set -eu
                kubectl get services -o json |
                  jq -r '.items[] | .metadata | select(.annotations["ndla.no/dev-tunnel-job"]) | "\(.name) \(.annotations["ndla.no/dev-tunnel-job"])"' |
                  while read -r service job; do
                    found=$(kubectl get job "$job" --ignore-not-found -o name) || continue
                    [ -z "$found" ] || continue
                    echo "Session $job is gone, pointing $service back at its own pods"
                    kubectl get service "$service" -o json |
                      jq -r '.metadata.annotations["ndla.no/dev-tunnel-restore"]' >/tmp/restore.json
                    kubectl patch service "$service" --type=json --patch-file=/tmp/restore.json || true
                  done
              EOT
              ]

              resources {
                requests = {
                  cpu    = "10m"
                  memory = "32Mi"
                }
                limits = {
                  memory = "128Mi"
                }
              }
            }
          }
        }
      }
    }
  }
}
