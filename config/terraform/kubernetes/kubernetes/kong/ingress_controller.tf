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
  depends_on       = [var.cert-manager, kubectl_manifest.gateway_crds, kubectl_manifest.gateway_rest]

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
        }[local.lookup_env]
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
          status_listen               = "0.0.0.0:8100"
          status_allowed_ips          = "0.0.0.0/0"
          nginx_http_lua_shared_dict  = "kong_proxy_cache 2048m"
          trusted_ips                 = "0.0.0.0/0,::/0"
          real_ip_header              = "proxy_protocol"
          real_ip_recursive           = "on"
        }
        proxy = {
          annotations = {
            "service.beta.kubernetes.io/aws-load-balancer-proxy-protocol" = "*"
          }
          tls = {
            parameters = [
              "http2",
              "proxy_protocol"
            ]
          }
        }
      }
    })
  ]
}
