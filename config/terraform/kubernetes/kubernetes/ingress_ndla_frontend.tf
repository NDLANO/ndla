locals {
  ndla_frontend_hosts = compact([
    local.host_helpers.ndlafrontend,
    local.host_helpers.ndlafrontendfriendly,
    local.host_helpers.tld_new,
    local.host_helpers.ndlafrontend_new,
    local.host_helpers.ndlafrontendfriendly_new,
  ])

  ndlafrontend_no_cache_config = <<EOF
    set $proxy_upstream_name "default-ndla-frontend-80";
    set $proxy_host          $proxy_upstream_name;
    proxy_cache off;
    proxy_pass http://upstream_balancer;
EOF

  nginx_compression_settings = <<EOF
gzip on;
gzip_vary off;
gzip_proxied any;
gzip_comp_level 6;
gzip_buffers 16 8k;
gzip_http_version 1.1;
gzip_types text/plain text/css application/json application/javascript application/octet-stream text/xml application/xml application/xml+rss text/javascript;

EOF

  rss_domain_part = var.env_name == "prod" ? "" : "${var.env_name}."
}

resource "kubernetes_ingress_v1" "ndla-frontend-ingress" {
  count = 1
  metadata {
    name = "ndla-frontend-ingress"
    annotations = {
      "helm.sh/resource-policy"                           = "keep"
      "kubernetes.io/ingress.class"                       = "nginx"
      "nginx.ingress.kubernetes.io/proxy-body-size"       = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"  = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"     = "256k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"           = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"       = "on"
      "nginx.ingress.kubernetes.io/enable-cors"           = "true"
      "nginx.ingress.kubernetes.io/server-snippet"        = <<EOF
${local.nginx_compression_settings}

add_header X-Cache-Status $upstream_cache_status;

proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;

proxy_cache shared_frontend_cache;

proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;

location /metrics { return 301 /404; }

location ~ /(om|about)/(.*)/rss.xml {
    proxy_cache off;
    proxy_pass https://api.${local.rss_domain_part}ndla.no/article-api/v2/articles/$2/rss.xml;
}

location ~* ^/(sitemap.*) {
    set $s3_bucket      '${var.env_name}.sitemap.ndla.s3.amazonaws.com';
    set $sitemap_url    'https://$s3_bucket/$1?';

    proxy_cache shared_frontend_cache;

    proxy_set_header       Referer  'ndla_proxy';
    proxy_pass             $sitemap_url;
}
EOF
      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF
location ~ /forlarere {
    return 301 https://statisk.ndla.no/forlarere/;
}

location ~ /minndla { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/minndla { ${local.ndlafrontend_no_cache_config} }
location ~ /login { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/login { ${local.ndlafrontend_no_cache_config} }
location ~ /logout { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/logout { ${local.ndlafrontend_no_cache_config} }
EOF
    }
  }

  spec {
    tls {
      hosts       = local.ndla_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.ndla_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "ndla-frontend"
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

resource "kubernetes_ingress_v1" "ndla-frontend-ingress-2" {
  count = 1
  metadata {
    name = "ndla-frontend"
    annotations = {
      "nginx.ingress.kubernetes.io/proxy-body-size"       = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"  = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"     = "256k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"           = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"       = "on"
      "nginx.ingress.kubernetes.io/enable-cors"           = "true"
      "nginx.ingress.kubernetes.io/server-snippet"        = <<EOF
${local.nginx_compression_settings}

add_header X-Cache-Status $upstream_cache_status;

proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;

proxy_cache shared_frontend_cache;

proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;

location /metrics { return 301 /404; }

location ~ /om/(.*)/rss.xml {
    proxy_cache off;
    proxy_pass https://api.${local.rss_domain_part}ndla.no/article-api/v2/articles/$1/rss.xml;
}

location ~* ^/(sitemap.*) {
    set $s3_bucket      '${var.env_name}.sitemap.ndla.s3.amazonaws.com';
    set $sitemap_url    'https://$s3_bucket/$1?';

    proxy_cache shared_frontend_cache;

    proxy_set_header       Referer  'ndla_proxy';
    proxy_pass             $sitemap_url;
}
EOF
      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF
location ~ /forlarere {
    return 301 https://statisk.ndla.no/forlarere/;
}

location ~ /minndla { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/minndla { ${local.ndlafrontend_no_cache_config} }
location ~ /login { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/login { ${local.ndlafrontend_no_cache_config} }
location ~ /logout { ${local.ndlafrontend_no_cache_config} }
location ~ /[a-z]+/logout { ${local.ndlafrontend_no_cache_config} }
EOF
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = local.ndla_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.ndla_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "ndla-frontend"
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
