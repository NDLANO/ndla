locals {
  slack_channel  = var.env_name == "prod" ? "ndla-monitoring" : "ndla-monitoring-test"
  grafana_domain = replace("grafana.${var.env_name}.ndla.no", "prod.", "")
}

resource "kubernetes_namespace" "monitoring-namespace" {
  metadata {
    name = "monitoring"
  }
}

// https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
resource "helm_release" "kube-prometheus-stack" {
  count      = 1
  chart      = "kube-prometheus-stack"
  name       = "monitoring-stack"
  repository = "https://prometheus-community.github.io/helm-charts"
  version    = "92.22.0"
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values     = [yamlencode(local.monitoring_stack_values)]


}

resource "kubernetes_secret" "grafana-database" {
  count = local.aws_count
  metadata {
    name      = "grafana-database"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
  }
  data = {
    GF_DATABASE_PASSWORD = local.environment.grafana-database-details.password
  }
}

resource "kubernetes_persistent_volume_v1" "prometheus_pv" {
  count = local.aws_count
  metadata {
    name = "prometheus-pv"
    labels = {
      "app.kubernetes.io/name" = "prometheus"
    }
  }

  spec {
    persistent_volume_source {
      aws_elastic_block_store {
        volume_id = local.environment.prometheus_volume_id
        fs_type   = "ext4"
      }
    }
    capacity = {
      storage = "200Gi"
    }
    access_modes                     = ["ReadWriteOnce"]
    persistent_volume_reclaim_policy = "Retain"
    storage_class_name               = "gp3"
  }
}

resource "kubernetes_secret" "grafana-datasources" {

  metadata {
    name      = "grafana-datasources"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_datasource = "1"
    }
  }

  data = {
    "datasources.yaml" = file("${path.module}/monitoring-config/datasources/cloudwatch.yaml")
  }
}

resource "kubernetes_config_map" "grafana-dashboards" {
  for_each = fileset("${path.module}/monitoring-config/dashboards", "*.json")
  metadata {
    name      = each.value
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_dashboard = "1"
    }
  }
  data = {
    (each.value) = file("${path.module}/monitoring-config/dashboards/${each.value}")
  }
}

resource "kubernetes_config_map" "grafana-dashboard-api-consumers" {
  count = local.aws_count
  metadata {
    name      = "api-consumers.json"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_dashboard = "1"
    }
  }
  data = {
    "api-consumers.json" = templatefile("${path.module}/monitoring-config/dashboard-templates/api-consumers.json.tftpl", {
      log_group_name = local.environment.api_cloudfront_access_log_group_name
      own_ips        = join(", ", formatlist("'%s'", local.environment.nat_public_ips))
    })
  }
}

data "onepassword_item" "grafana-slack-app-token" {
  title = "knowit-slack-token"
  vault = data.onepassword_vault.ndla-vault.uuid
}

resource "kubernetes_secret" "grafana-contact-point" {
  count = local.aws_count
  metadata {
    name      = "grafana-contact-point"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_alert = "1"
    }
  }
  data = {
    "contact-point.yaml" = <<EOF
apiVersion: 1
contactPoints:
    - orgId: 1
      name: slack-monitoring
      receivers:
        - uid: adkzjl87fmewwb
          type: slack
          settings:
            recipient: ${local.slack_channel}
            token: ${data.onepassword_item.grafana-slack-app-token.credential}
          disableResolveMessage: false
EOF
  }
}

resource "kubernetes_secret" "grafana-alerts" {
  for_each = fileset("${path.module}/monitoring-config/alerts", "*.yaml")
  metadata {
    name      = each.value
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_alert = "1"
    }
  }
  data = {
    (each.value) = file("${path.module}/monitoring-config/alerts/${each.value}")
  }
}

resource "kubernetes_secret" "grafana-noticiation-policy" {
  count = local.aws_count
  metadata {
    name      = "grafana-notification-policy"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    labels = {
      grafana_alert = "1"
    }

  }
  data = {
    "notification-policy.yaml" = <<EOF
apiVersion: 1
policies:
    - orgId: 1
      receiver: slack-monitoring
      group_by:
        - grafana_folder
        - alertname
EOF
  }
}
