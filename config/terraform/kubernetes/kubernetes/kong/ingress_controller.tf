locals {
  nginx_compression_settings = {
  }
}

resource "helm_release" "kong-ingress-controller" {
  name      = "kong"
  chart     = "ingress"
  version   = "0.21.0"
  namespace = local.kong_namespace

  repository       = var.helm_repositories.kong.url
  create_namespace = true
  depends_on       = [var.cert-manager]

  values = [
    yamlencode({
      controller = {
        replicaCount = 2
        env = {
          router_flavor = "expressions"
        }
      }
      gateway = {
        replicaCount = {
          test    = 2
          staging = 2
          prod    = 8
        }[var.env_name]
        env = {
          nginx_proxy_client_max_body_size = "0"
          nginx_proxy_proxy_buffers        = "8 256k"
          nginx_proxy_proxy_buffer_size    = "256k"
          nginx_proxy_proxy_buffering      = "on"

          nginx_proxy_gzip            = "on"
          nginx_proxy_gzip_types      = "text/plain text/css application/json application/javascript application/octet-stream text/xml application/xml application/xml+rss text/javascript"
          nginx_proxy_gzip_proxied    = "any"
          nginx_proxy_gzip_comp_level = "6"
          router_flavor               = "expressions"
        }
      }
    })
  ]
}
