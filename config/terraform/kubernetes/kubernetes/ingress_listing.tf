locals {
  listing_frontend_hosts = compact([
    local.host_helpers.listingfrontend,
    local.host_helpers.listingfrontendfriendly,
    local.host_helpers.listingfrontend_new,
    local.host_helpers.listingfrontendfriendly_new,
  ])
}

resource "kubernetes_ingress_v1" "listing-frontend-ingress" {
  count = 1
  metadata {
    name = "listing-frontend-ingress"
    annotations = {
      "helm.sh/resource-policy"                           = "keep"
      "kubernetes.io/ingress.class"                       = "nginx"
      "nginx.ingress.kubernetes.io/rewrite-target"        = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"       = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"  = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"     = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"           = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"       = "on"
      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF

${local.nginx_compression_settings}

add_header TheNewIngress "listing-frontend-ingress";

add_header X-Cache-Status $upstream_cache_status;
proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;
proxy_cache shared_frontend_cache;
proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;
EOF
    }
  }

  spec {
    tls {
      hosts       = local.listing_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.listing_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "listing-frontend"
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
}

resource "kubernetes_ingress_v1" "listing-frontend-ingress-2" {
  metadata {
    name = "listing-frontend"
    annotations = {
      "nginx.ingress.kubernetes.io/rewrite-target"        = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"       = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"  = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"     = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"           = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"       = "on"
      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF

${local.nginx_compression_settings}

add_header TheNewIngress "listing-frontend-ingress";

add_header X-Cache-Status $upstream_cache_status;
proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;
proxy_cache shared_frontend_cache;
proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;
EOF
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = local.listing_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.listing_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "listing-frontend"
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
}
