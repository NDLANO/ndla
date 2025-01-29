locals {
  ndla_frontend_redirect_hosts = compact([
    local.host_helpers.ndlafrontendfriendly_new,
  ])
}

resource "kubernetes_ingress_v1" "ndla-frontend-redirect-ingress" {
  count = 1
  metadata {
    name = "ndla-frontend-redirect"
    annotations = {
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "256k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"      = "on"
      "nginx.ingress.kubernetes.io/enable-cors"          = "true"
      "nginx.ingress.kubernetes.io/server-snippet"       = <<EOF
${local.nginx_compression_settings}
      return 301 https://${local.host_helpers.tld_new}$request_uri;
EOF
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = local.ndla_frontend_redirect_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.ndla_frontend_redirect_hosts
      content {
        host = rule.value
      }
    }
  }
}
