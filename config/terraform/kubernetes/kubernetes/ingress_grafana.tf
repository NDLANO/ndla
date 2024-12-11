
locals {
  grafana_certificate_secret = "grafana-certificate-secret-${local.letsencrypt_env}"
  grafana_certificate = {
    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "grafana-certificate"
      namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    }
    spec = {
      secretName = local.grafana_certificate_secret
      dnsNames   = [local.host_helpers.grafana]
      issuerRef = {
        name = local.cluster_issuer_name
        kind = "ClusterIssuer"
      }
    }
  }
}

resource "kubectl_manifest" "grafana-certificate" {
  count     = 1
  yaml_body = yamlencode(local.grafana_certificate)
}

resource "kubernetes_ingress_v1" "grafana-ingress" {
  count = 1
  metadata {
    name      = "grafana-ingress"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    annotations = {
      "helm.sh/resource-policy"                          = "keep"
      "kubernetes.io/ingress.class"                      = "nginx"
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/server-snippet"       = <<EOF
        location /metrics { return 404; }
      EOF
    }
  }
  spec {
    tls {
      hosts       = [local.host_helpers.grafana]
      secret_name = local.grafana_certificate_secret
    }

    rule {
      host = local.host_helpers.grafana
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "monitoring-stack-grafana"
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_ingress_v1" "grafana-ingress-2" {
  metadata {
    name      = "grafana"
    namespace = kubernetes_namespace.monitoring-namespace.metadata.0.name
    annotations = {
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/server-snippet"       = <<EOF
        location /metrics { return 404; }
      EOF
    }
  }
  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = [local.host_helpers.grafana]
      secret_name = local.grafana_certificate_secret
    }

    rule {
      host = local.host_helpers.grafana
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "monitoring-stack-grafana"
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}
