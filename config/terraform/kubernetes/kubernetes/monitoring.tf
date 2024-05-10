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
  chart      = "kube-prometheus-stack"
  name       = "monitoring-stack"
  repository = local.helm_repositories.prometheus_community.url
  version    = "58.0.0"
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values = [
    file("${path.module}/monitoring-config/prometheus-values.yaml")
  ]

  set {
    name  = "grafana.adminPassword"
    value = local.grafana_password
  }

  set {
    name  = "grafana.grafana\\.ini.server.domain"
    value = local.grafana_domain
  }

  set {
    name  = "grafana.grafana\\.ini.server.root_url"
    value = "https://${local.grafana_domain}"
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
    "datasources.yaml" = <<EOF
apiVersion: 1

datasources:
  - name: CloudWatch
    type: cloudwatch
    jsonData:
      authType: keys
      defaultRegion: eu-west-1
    secureJsonData:
      accessKey: '${data.terraform_remote_state.environment.outputs.grafana-user.access_key_id}'
      secretKey: '${data.terraform_remote_state.environment.outputs.grafana-user.access_key_secret}'
EOF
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

resource "kubernetes_secret" "grafana-contact-point" {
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
            token: ${local.slack_app_token}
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
      receiver: grafana-default-email
      group_by:
        - grafana_folder
        - alertname
      routes:
        - receiver: slack-monitoring
          object_matchers:
            - - notify_slack
              - =
              - "true"
EOF
  }
}
