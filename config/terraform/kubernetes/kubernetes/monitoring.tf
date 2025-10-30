locals {
  slack_channel  = var.env_name == "prod" ? "ndla-monitoring" : "ndla-monitoring-test"
  grafana_domain = replace("grafana.${var.env_name}.ndla.no", "prod.", "")
}

resource "kubernetes_namespace" "monitoring-namespace" {
  metadata {
    name = "monitoring"
  }
}

data "local_file" "kube-prometheus-stack-version" {
  filename = "${path.module}/kube-prometheus-stack-version.txt"
}

// https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
resource "helm_release" "kube-prometheus-stack" {
  count      = local.aws_count # TODO: This should work locally as well, but not right now boss
  chart      = "kube-prometheus-stack"
  name       = "monitoring-stack"
  repository = local.helm_repositories.prometheus_community.url
  version    = trimspace(data.local_file.kube-prometheus-stack-version.content)
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values = [
    file("${path.module}/monitoring-config/prometheus-values.yaml")
  ]

  set = concat([{
    name  = "grafana.adminPassword"
    value = local.grafana_password
    }, {
    name  = "grafana.grafana\\.ini.server.domain"
    value = local.grafana_domain
    }, {
    name  = "grafana.grafana\\.ini.server.root_url"
    value = "https://${local.grafana_domain}"
    }, {
    name  = "grafana.persistence.enabled"
    value = local.is_aws ? "true" : "false"
    }], local.is_aws ? [{
    name  = "grafana.persistence.existingClaim"
    value = kubernetes_persistent_volume_claim_v1.grafana_pvc.0.metadata.0.name
    }, {
    name  = "prometheus.prometheusSpec.storageSpec.volumeClaimTemplate.spec.selector.matchLabels.app\\.kubernetes\\.io/name"
    value = "prometheus"
    }, {
    name  = "prometheus.prometheusSpec.storageSpec.volumeClaimTemplate.spec.storageClassName"
    value = "gp3"
    }, {
    name  = "prometheus.prometheusSpec.storageSpec.volumeClaimTemplate.spec.resources.requests.storage"
    value = "200Gi"
    }, {
    name  = "prometheus.prometheusSpec.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].values[0]"
    value = local.environment.prometheus_volume_availability_zone
    }, {
    name  = "grafana.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].values[0]"
    value = local.environment.grafana_volume_availability_zone
    }
  ] : [])

}

resource "kubernetes_persistent_volume_v1" "grafana_pv" {
  count = local.aws_count
  metadata {
    name = "grafana-pv"
    labels = {
      "app.kubernetes.io/name" = "grafana"
    }
  }

  spec {
    persistent_volume_source {
      aws_elastic_block_store {
        volume_id = local.environment.grafana_volume_id
        fs_type   = "ext4"
      }
    }
    capacity = {
      storage = "20Gi"
    }
    access_modes                     = ["ReadWriteOnce"]
    persistent_volume_reclaim_policy = "Retain"
    storage_class_name               = "gp3"
  }
}

resource "kubernetes_persistent_volume_claim_v1" "grafana_pvc" {
  count = local.aws_count
  metadata {
    name      = "grafana-pvc"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
  }
  spec {
    selector {
      match_labels = {
        "app.kubernetes.io/name" = "grafana"
      }
    }
    access_modes       = ["ReadWriteOnce"]
    storage_class_name = "gp3"
    resources {
      requests = {
        storage = "20Gi"
      }
    }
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
    "datasources.yaml" = <<EOF
apiVersion: 1

datasources:
  - name: CloudWatch
    type: cloudwatch
    jsonData:
      authType: keys
      defaultRegion: eu-west-1
    secureJsonData:
      accessKey: '${local.environment.grafana-user.access_key_id}'
      secretKey: '${local.environment.grafana-user.access_key_secret}'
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
